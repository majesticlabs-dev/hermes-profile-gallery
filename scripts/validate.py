#!/usr/bin/env python3
"""Validate the Hermes Profile Gallery with Python's standard library only."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any, Optional
from urllib.parse import unquote, urlsplit

KEBAB = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ENV_NAME = re.compile(r"^[A-Z][A-Z0-9_]*$")
MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
METADATA_LINE = re.compile(r"^\*\*(?P<key>[^*]+):\*\*\s*(?P<value>.*?)\s*$")
PLACEHOLDER_EVIDENCE = re.compile(
    r"\b(?:TODO|TBD|PLACEHOLDER)\b|^\s*\.\.\.\s*$",
    re.IGNORECASE | re.MULTILINE,
)

ROOT_FIELDS = {"schema_version", "generated_by", "description", "profiles"}
PROFILE_FIELDS = {
    "slug",
    "name",
    "status",
    "trust_level",
    "category",
    "summary",
    "source_repo",
    "install",
    "maintainer",
    "profile_page",
    "required_env",
    "included",
    "safety_notes",
    "last_reviewed",
}
INCLUDED_FIELDS = {"skills", "cron", "mcp", "tools"}
ALLOWED_STATUSES = {"seed", "candidate", "listed"}
ALLOWED_TRUST_LEVELS = {"official", "verified", "community", "experimental"}
ADMISSION_SECTIONS = {
    "Install",
    "Positive path",
    "Boundary / failure case",
    "Safety notes",
    "Last-reviewed evidence",
}
FORBIDDEN_NAMES = {
    ".env",
    ".DS_Store",
    ".coverage",
    ".hermes_history",
    ".update_check",
    "active_profile",
    "auth.lock",
    "auth.json",
    "coverage.xml",
    "gateway.pid",
    "gateway_state.json",
    "hermes_state.db",
    "processes.json",
    "response_store.db",
    "response_store.db-shm",
    "response_store.db-wal",
    "state.db",
    "state.db-shm",
    "state.db-wal",
}
FORBIDDEN_DIRECTORIES = {
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "audio_cache",
    "backups",
    "browser_screenshots",
    "build",
    "cache",
    "checkpoints",
    "dist",
    "document_cache",
    "home",
    "image_cache",
    "local",
    "logs",
    "memories",
    "node_modules",
    "plans",
    "sandboxes",
    "sessions",
    "workspace",
}
FORBIDDEN_SUFFIXES = {
    ".db",
    ".db-shm",
    ".db-wal",
    ".log",
    ".pyc",
    ".pyo",
    ".sqlite",
    ".sqlite3",
}
IGNORED_DIRECTORIES = {".git"}


def add_error(errors: list[str], message: str) -> None:
    errors.append(message)


def load_registry(root: Path, errors: list[str]) -> Any:
    path = root / "registry.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        add_error(errors, "Missing required file: registry.json")
    except json.JSONDecodeError as exc:
        add_error(errors, f"Invalid JSON in registry.json:{exc.lineno}:{exc.colno}: {exc.msg}")
    return None


def nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_string_array(value: Any, prefix: str, errors: list[str]) -> None:
    if not isinstance(value, list) or any(not nonempty_string(item) for item in value):
        add_error(errors, f"{prefix} must be an array of nonempty strings")
        return
    if len(value) != len(set(value)):
        add_error(errors, f"{prefix} must not contain duplicates")


def read_profile_page(root: Path, relative: Any, prefix: str, errors: list[str]) -> str:
    if not nonempty_string(relative):
        return ""
    page = (root / relative).resolve()
    try:
        page.relative_to(root)
    except ValueError:
        add_error(errors, f"{prefix}.profile_page must stay within the repository")
        return ""
    if not page.is_file():
        add_error(errors, f"{prefix}.profile_page does not exist: {relative}")
        return ""
    return page.read_text(encoding="utf-8")


def parse_page(content: str) -> tuple[str, dict[str, str], dict[str, str]]:
    title = ""
    metadata: dict[str, str] = {}
    sections: dict[str, str] = {}
    current_section = ""
    body: list[str] = []

    for line in content.splitlines():
        if not title and line.startswith("# "):
            title = line[2:].strip()
        metadata_match = METADATA_LINE.match(line)
        if metadata_match:
            metadata[metadata_match.group("key").strip().casefold()] = metadata_match.group(
                "value"
            ).strip()
        if line.startswith("## "):
            if current_section:
                sections[current_section] = "\n".join(body).strip()
            current_section = line[3:].strip()
            body = []
        elif current_section:
            body.append(line)
    if current_section:
        sections[current_section] = "\n".join(body).strip()
    return title, metadata, sections


def validate_page_consistency(
    entry: dict[str, Any], prefix: str, content: str, errors: list[str]
) -> None:
    if not content:
        return
    title, metadata, sections = parse_page(content)
    if title != entry.get("name"):
        add_error(errors, f"{prefix}.name does not match profile page title")

    comparisons = {
        "maintainer": entry.get("maintainer"),
        "source": entry.get("source_repo"),
        "last reviewed": entry.get("last_reviewed"),
    }
    for page_field, expected in comparisons.items():
        if metadata.get(page_field) != expected:
            registry_field = page_field.replace(" ", "_").replace("source", "source_repo")
            add_error(errors, f"{prefix}.{registry_field} does not match profile page")

    trust = metadata.get("trust level", "").casefold()
    if trust != entry.get("trust_level"):
        add_error(errors, f"{prefix}.trust_level does not match profile page")
    page_status = metadata.get("status", "").split("/", 1)[0].strip().casefold()
    if page_status != entry.get("status"):
        add_error(errors, f"{prefix}.status does not match profile page")

    install = entry.get("install")
    if isinstance(install, str) and install.strip() and install not in content:
        add_error(errors, f"{prefix}.install command is not documented on profile page")

    if entry.get("status") == "listed":
        for required in sorted(ADMISSION_SECTIONS):
            evidence = sections.get(required, "").strip()
            if not evidence:
                add_error(errors, f"{prefix}.profile_page missing admission evidence: ## {required}")
            elif PLACEHOLDER_EVIDENCE.search(evidence):
                add_error(
                    errors,
                    f"{prefix}.profile_page has placeholder admission evidence: ## {required}",
                )
    elif entry.get("status") in {"seed", "candidate"}:
        gap = sections.get("Current gap", "")
        if not gap.strip() or PLACEHOLDER_EVIDENCE.search(gap):
            add_error(errors, f"{prefix}.profile_page must document the pre-admission Current gap")
        elif entry.get("status") == "seed" and "distribution.yaml" not in gap:
            add_error(
                errors,
                f"{prefix}.profile_page must document the seed's missing distribution.yaml",
            )


def validate_profile(
    root: Path,
    entry: Any,
    index: int,
    slugs: set[str],
    pages: set[str],
    errors: list[str],
) -> None:
    prefix = f"registry.json profiles[{index}]"
    if not isinstance(entry, dict):
        add_error(errors, f"{prefix} must be an object")
        return

    missing = PROFILE_FIELDS - set(entry)
    extra = set(entry) - PROFILE_FIELDS
    for field in sorted(missing):
        add_error(errors, f"{prefix} missing field: {field}")
    for field in sorted(extra):
        add_error(errors, f"{prefix} has unsupported field: {field}")

    slug = entry.get("slug")
    if not isinstance(slug, str) or not KEBAB.fullmatch(slug):
        add_error(errors, f"{prefix}.slug must be lowercase kebab-case")
    elif slug in slugs:
        add_error(errors, f"{prefix}.slug duplicates {slug}")
    else:
        slugs.add(slug)

    for field in ("name", "summary", "source_repo", "install", "maintainer", "profile_page"):
        if not nonempty_string(entry.get(field)):
            add_error(errors, f"{prefix}.{field} must be a nonempty string")

    if entry.get("status") not in ALLOWED_STATUSES:
        add_error(errors, f"{prefix}.status must be one of {', '.join(sorted(ALLOWED_STATUSES))}")
    if entry.get("trust_level") not in ALLOWED_TRUST_LEVELS:
        add_error(
            errors,
            f"{prefix}.trust_level must be one of {', '.join(sorted(ALLOWED_TRUST_LEVELS))}",
        )
    category = entry.get("category")
    if not isinstance(category, str) or not KEBAB.fullmatch(category):
        add_error(errors, f"{prefix}.category must be lowercase kebab-case")

    source_repo = entry.get("source_repo")
    if (
        isinstance(source_repo, str)
        and source_repo.strip()
        and not source_repo.startswith("https://")
    ):
        add_error(errors, f"{prefix}.source_repo must use https://")
    install = entry.get("install")
    if (
        isinstance(install, str)
        and install.strip()
        and not install.startswith("hermes profile install ")
    ):
        add_error(errors, f"{prefix}.install must be a hermes profile install command")

    profile_page = entry.get("profile_page")
    expected_page = f"profiles/{slug}.md"
    if isinstance(slug, str) and profile_page != expected_page:
        add_error(errors, f"{prefix}.profile_page must be {expected_page}")
    if isinstance(profile_page, str):
        if profile_page in pages:
            add_error(errors, f"{prefix}.profile_page duplicates {profile_page}")
        pages.add(profile_page)

    required_env = entry.get("required_env")
    validate_string_array(required_env, f"{prefix}.required_env", errors)
    if isinstance(required_env, list):
        for env_name in required_env:
            if isinstance(env_name, str) and not ENV_NAME.fullmatch(env_name):
                add_error(errors, f"{prefix}.required_env contains invalid name: {env_name}")

    included = entry.get("included")
    if not isinstance(included, dict):
        add_error(errors, f"{prefix}.included must be an object")
    else:
        if set(included) != INCLUDED_FIELDS:
            add_error(
                errors,
                f"{prefix}.included must contain exactly: {', '.join(sorted(INCLUDED_FIELDS))}",
            )
        for field in sorted(INCLUDED_FIELDS):
            validate_string_array(included.get(field), f"{prefix}.included.{field}", errors)

    validate_string_array(entry.get("safety_notes"), f"{prefix}.safety_notes", errors)
    if isinstance(entry.get("safety_notes"), list) and not entry["safety_notes"]:
        add_error(errors, f"{prefix}.safety_notes must not be empty")

    reviewed = entry.get("last_reviewed")
    if not isinstance(reviewed, str) or not reviewed.strip():
        add_error(errors, f"{prefix}.last_reviewed must be an ISO date")
    else:
        try:
            date.fromisoformat(reviewed)
        except ValueError:
            add_error(errors, f"{prefix}.last_reviewed must be an ISO date")

    content = read_profile_page(root, profile_page, prefix, errors)
    validate_page_consistency(entry, prefix, content, errors)


def validate_registry(root: Path, registry: Any, errors: list[str]) -> int:
    if not isinstance(registry, dict):
        if registry is not None:
            add_error(errors, "registry.json must contain an object")
        return 0
    if set(registry) != ROOT_FIELDS:
        missing = ROOT_FIELDS - set(registry)
        extra = set(registry) - ROOT_FIELDS
        for field in sorted(missing):
            add_error(errors, f"registry.json missing field: {field}")
        for field in sorted(extra):
            add_error(errors, f"registry.json has unsupported field: {field}")
    if registry.get("schema_version") != "0.1.0":
        add_error(errors, "registry.json schema_version must be 0.1.0")
    if registry.get("generated_by") != "hermes-profile-gallery":
        add_error(errors, "registry.json generated_by must be hermes-profile-gallery")
    if not nonempty_string(registry.get("description")):
        add_error(errors, "registry.json description must be a nonempty string")

    profiles = registry.get("profiles")
    if not isinstance(profiles, list) or not profiles:
        add_error(errors, "registry.json profiles must be a nonempty array")
        return 0
    slugs: set[str] = set()
    pages: set[str] = set()
    for index, entry in enumerate(profiles):
        validate_profile(root, entry, index, slugs, pages, errors)
    return len(profiles)


def iter_repository_paths(root: Path):
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if any(part in IGNORED_DIRECTORIES for part in relative.parts):
            continue
        yield path, relative


def validate_forbidden_artifacts(root: Path, errors: list[str]) -> None:
    reported: set[str] = set()
    for path, relative in iter_repository_paths(root):
        parts = set(relative.parts)
        forbidden = (
            path.name in FORBIDDEN_NAMES
            or (path.name.startswith(".env.") and path.name != ".env.EXAMPLE")
            or bool(parts & FORBIDDEN_DIRECTORIES)
            or any(part.endswith("_cache") for part in relative.parts)
            or path.name.endswith(".pid")
            or (path.name.startswith("gateway") and path.name.endswith(".json"))
            or ".db" in path.name
            or path.suffix in FORBIDDEN_SUFFIXES
        )
        if forbidden:
            label = relative.as_posix()
            if label not in reported:
                add_error(errors, f"{relative}: forbidden private/generated artifact")
                reported.add(label)
        if path.is_symlink():
            add_error(errors, f"{relative}: symlinks are not allowed in profile distributions")


def validate_secrets(root: Path, errors: list[str]) -> None:
    patterns = [
        ("private key", re.compile(r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----")),
        ("OpenAI-style key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b")),
        ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
        ("GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
        ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b")),
    ]
    aws_pattern = re.compile(r"\bAKIA[0-9A-Z]{16}\b")
    assigned_pattern = re.compile(
        r"(?i)(api[_-]?key|secret|token)\s*[:=]\s*['\"]?[A-Za-z0-9+/=_-]{20,}"
    )
    for path, relative in iter_repository_paths(root):
        if not path.is_file() or path.is_symlink():
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for label, pattern in patterns:
            if pattern.search(content):
                add_error(errors, f"{relative}: possible {label}")
        if aws_pattern.search(content):
            add_error(errors, f"{relative}: possible AWS access key")
        if assigned_pattern.search(content):
            add_error(errors, f"{relative}: possible assigned secret")


def strip_fenced_code(content: str) -> str:
    lines: list[str] = []
    in_fence = False
    for line in content.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            lines.append(line)
    return "\n".join(lines)


def local_link_target(raw_target: str) -> str:
    target = raw_target.strip()
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1].strip()
    else:
        target = target.split(maxsplit=1)[0]
    return unquote(urlsplit(target).path)


def validate_markdown_links(root: Path, errors: list[str]) -> None:
    for markdown in sorted(root.rglob("*.md")):
        relative = markdown.relative_to(root)
        if any(part in IGNORED_DIRECTORIES for part in relative.parts):
            continue
        content = strip_fenced_code(markdown.read_text(encoding="utf-8"))
        for match in MARKDOWN_LINK.finditer(content):
            raw_target = match.group(1)
            parsed = urlsplit(raw_target.strip().strip("<>"))
            if parsed.scheme or parsed.netloc or raw_target.startswith("#"):
                continue
            target_text = local_link_target(raw_target)
            if not target_text:
                continue
            target = root / target_text.lstrip("/") if target_text.startswith("/") else markdown.parent / target_text
            try:
                target.resolve().relative_to(root)
            except ValueError:
                add_error(errors, f"{relative}: local Markdown link leaves repository: {raw_target}")
                continue
            if not target.exists():
                add_error(errors, f"{relative}: broken local Markdown link: {raw_target}")


def validate_repository(root: Path) -> list[str]:
    root = root.resolve()
    errors: list[str] = []
    registry = load_registry(root, errors)
    validate_registry(root, registry, errors)
    validate_markdown_links(root, errors)
    validate_forbidden_artifacts(root, errors)
    validate_secrets(root, errors)
    return errors


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Gallery repository root (defaults to this checkout).",
    )
    args = parser.parse_args(argv)
    errors = validate_repository(args.root)
    if errors:
        print(f"Validation failed with {len(errors)} error(s):")
        for error in errors:
            print(f"  - {error}")
        return 1

    registry = json.loads((args.root / "registry.json").read_text(encoding="utf-8"))
    print(
        "Validation passed: "
        f"{len(registry['profiles'])} profile(s), registry contract consistent, "
        "local Markdown links resolved, no forbidden artifacts or common secret patterns detected."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
