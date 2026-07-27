from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "validate.py"
SPEC = importlib.util.spec_from_file_location("gallery_validate", MODULE_PATH)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


class GalleryFixture:
    def __init__(self, root: Path) -> None:
        self.root = root
        (root / "profiles").mkdir(parents=True)
        (root / "README.md").write_text(
            "# Gallery\n\nSee the [profile index](profiles/index.md).\n",
            encoding="utf-8",
        )
        (root / "profiles" / "index.md").write_text(
            "# Profiles\n\n- [Example Profile](example-profile.md)\n",
            encoding="utf-8",
        )
        (root / "profiles" / "example-profile.md").write_text(
            """# Example Profile

**Trust level:** Community
**Status:** Listed
**Maintainer:** Example Maintainer
**Source:** https://github.com/example/example-profile
**Last reviewed:** 2026-06-19

## Install

`hermes profile install github.com/example/example-profile --alias`

## Positive path

Install into a clean profile, inspect its declared components, and run the documented smoke prompt.

## Boundary / failure case

Installation must stop if the distribution manifest or a required environment variable is missing.

## Safety notes

Review tool and cron side effects before enabling them.

## Last-reviewed evidence

On 2026-06-19, a clean install, component inspection, and smoke prompt completed successfully.
""",
            encoding="utf-8",
        )
        self.registry = {
            "schema_version": "0.1.0",
            "generated_by": "hermes-profile-gallery",
            "description": "Test registry.",
            "profiles": [
                {
                    "slug": "example-profile",
                    "name": "Example Profile",
                    "status": "listed",
                    "trust_level": "community",
                    "category": "operations",
                    "summary": "A complete example profile used by validator tests.",
                    "source_repo": "https://github.com/example/example-profile",
                    "install": "hermes profile install github.com/example/example-profile --alias",
                    "maintainer": "Example Maintainer",
                    "profile_page": "profiles/example-profile.md",
                    "required_env": [],
                    "included": {"skills": [], "cron": [], "mcp": [], "tools": []},
                    "safety_notes": [
                        "Review tool and cron side effects before enabling them."
                    ],
                    "last_reviewed": "2026-06-19",
                }
            ],
        }
        self.write_registry()

    def write_registry(self) -> None:
        (self.root / "registry.json").write_text(
            json.dumps(self.registry, indent=2) + "\n",
            encoding="utf-8",
        )


class ValidatorTests(unittest.TestCase):
    def make_gallery(self) -> tuple[tempfile.TemporaryDirectory[str], GalleryFixture]:
        temp = tempfile.TemporaryDirectory()
        return temp, GalleryFixture(Path(temp.name))

    def assert_error_contains(self, errors: list[str], text: str) -> None:
        self.assertTrue(
            any(text in error for error in errors),
            f"Expected {text!r} in {errors}",
        )

    def test_valid_gallery_passes(self) -> None:
        temp, gallery = self.make_gallery()
        with temp:
            self.assertEqual([], validator.validate_repository(gallery.root))

    def test_malformed_registry_entry_is_rejected(self) -> None:
        temp, gallery = self.make_gallery()
        with temp:
            del gallery.registry["profiles"][0]["install"]
            gallery.write_registry()
            errors = validator.validate_repository(gallery.root)
            self.assert_error_contains(errors, "profiles[0] missing field: install")

    def test_profile_page_cannot_leave_repository(self) -> None:
        temp, gallery = self.make_gallery()
        with temp:
            gallery.registry["profiles"][0]["profile_page"] = "../outside.md"
            gallery.write_registry()
            errors = validator.validate_repository(gallery.root)
            self.assert_error_contains(errors, "profile_page must stay within the repository")

    def test_registry_and_profile_page_mismatch_is_rejected(self) -> None:
        temp, gallery = self.make_gallery()
        with temp:
            gallery.registry["profiles"][0]["maintainer"] = "Someone Else"
            gallery.write_registry()
            errors = validator.validate_repository(gallery.root)
            self.assert_error_contains(errors, "maintainer does not match profile page")

    def test_broken_local_markdown_link_is_rejected(self) -> None:
        temp, gallery = self.make_gallery()
        with temp:
            (gallery.root / "README.md").write_text(
                "# Gallery\n\n[Missing](docs/missing.md)\n",
                encoding="utf-8",
            )
            errors = validator.validate_repository(gallery.root)
            self.assert_error_contains(errors, "broken local Markdown link")

    def test_private_profile_state_is_rejected(self) -> None:
        temp, gallery = self.make_gallery()
        with temp:
            private_file = gallery.root / "profiles" / "memories" / "user.json"
            private_file.parent.mkdir()
            private_file.write_text("{}\n", encoding="utf-8")
            errors = validator.validate_repository(gallery.root)
            self.assert_error_contains(errors, "forbidden private/generated artifact")

    def test_alternate_runtime_database_is_rejected(self) -> None:
        temp, gallery = self.make_gallery()
        with temp:
            (gallery.root / "response_store.db-wal").write_text("runtime state\n", encoding="utf-8")
            errors = validator.validate_repository(gallery.root)
            self.assert_error_contains(errors, "forbidden private/generated artifact")

    def test_named_cache_directory_is_rejected(self) -> None:
        temp, gallery = self.make_gallery()
        with temp:
            cache_file = gallery.root / "image_cache" / "generated.png"
            cache_file.parent.mkdir()
            cache_file.write_bytes(b"generated")
            errors = validator.validate_repository(gallery.root)
            self.assert_error_contains(errors, "forbidden private/generated artifact")

    def test_wildcard_runtime_artifacts_are_rejected(self) -> None:
        for relative in (
            "worker.pid",
            "gateway_credentials.json",
            "state.db-journal",
            "state.db.backup",
            "custom_cache/generated.bin",
        ):
            with self.subTest(relative=relative):
                temp, gallery = self.make_gallery()
                with temp:
                    artifact = gallery.root / relative
                    artifact.parent.mkdir(parents=True, exist_ok=True)
                    artifact.write_text("runtime state\n", encoding="utf-8")
                    errors = validator.validate_repository(gallery.root)
                    self.assert_error_contains(errors, "forbidden private/generated artifact")

    def test_unredacted_env_file_is_rejected(self) -> None:
        temp, gallery = self.make_gallery()
        with temp:
            (gallery.root / ".env.local").write_text(
                "EXAMPLE_API_KEY=not-a-real-value\n", encoding="utf-8"
            )
            errors = validator.validate_repository(gallery.root)
            self.assert_error_contains(errors, "forbidden private/generated artifact")

    def test_secret_like_content_is_rejected(self) -> None:
        temp, gallery = self.make_gallery()
        with temp:
            marker = "gh" + "p_" + "A" * 36
            (gallery.root / "leaked.txt").write_text(marker, encoding="utf-8")
            errors = validator.validate_repository(gallery.root)
            self.assert_error_contains(errors, "possible GitHub token")

    def test_secret_variants_are_rejected_without_flagging_prefix_docs(self) -> None:
        assigned_secret = "api_" + "key=" + "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789\n"
        private_key = (
            "-----BEGIN "
            + "RSA PRIVATE KEY-----\nplaceholder\n-----END "
            + "RSA PRIVATE KEY-----\n"
        )
        cases = (
            ("unquoted.txt", assigned_secret, "possible assigned secret"),
            ("private.pem", private_key, "possible private key"),
        )
        for relative, content, expected in cases:
            with self.subTest(relative=relative):
                temp, gallery = self.make_gallery()
                with temp:
                    (gallery.root / relative).write_text(content, encoding="utf-8")
                    errors = validator.validate_repository(gallery.root)
                    self.assert_error_contains(errors, expected)

        temp, gallery = self.make_gallery()
        with temp:
            (gallery.root / "token-prefixes.md").write_text(
                "# Token prefixes\n\nNever commit strings beginning with `xoxb-`.\n",
                encoding="utf-8",
            )
            self.assertEqual([], validator.validate_repository(gallery.root))

    def test_candidate_requires_current_gap(self) -> None:
        temp, gallery = self.make_gallery()
        with temp:
            gallery.registry["profiles"][0]["status"] = "candidate"
            gallery.write_registry()
            page = gallery.root / "profiles" / "example-profile.md"
            page.write_text(
                page.read_text(encoding="utf-8").replace(
                    "**Status:** Listed", "**Status:** Candidate"
                ),
                encoding="utf-8",
            )
            errors = validator.validate_repository(gallery.root)
            self.assert_error_contains(errors, "must document the pre-admission Current gap")

    def test_listed_profile_rejects_placeholder_admission_evidence(self) -> None:
        temp, gallery = self.make_gallery()
        with temp:
            page = gallery.root / "profiles" / "example-profile.md"
            page.write_text(
                page.read_text(encoding="utf-8").replace(
                    "Install into a clean profile, inspect its declared components, and run the documented smoke prompt.",
                    "TODO",
                ),
                encoding="utf-8",
            )
            errors = validator.validate_repository(gallery.root)
            self.assert_error_contains(errors, "has placeholder admission evidence: ## Positive path")


if __name__ == "__main__":
    unittest.main()
