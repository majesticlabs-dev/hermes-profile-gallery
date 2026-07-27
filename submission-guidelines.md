# Submission Guidelines

Use this when proposing a new Hermes profile distribution for the gallery.

## Required files in the profile repo

- `distribution.yaml`
- `README.md`
- `.env.EXAMPLE` if credentials are needed
- `SOUL.md` or equivalent profile identity file
- Any bundled `skills/`, `cron/`, or `mcp.json` files referenced by the README

## Required metadata

Include in the profile page and `registry.json` entry:

- Name
- Slug
- Source repo
- Maintainer
- Trust level
- Status
- Category
- One-line summary
- Install command
- Required env vars
- Included skills/tools/MCP/cron jobs
- Safety notes
- Last-reviewed date

The registry contract is intentionally deterministic: every entry uses the same fields, `included` contains exactly `skills`, `cron`, `mcp`, and `tools`, and profile-page metadata must match the registry. Run `python3 -B scripts/validate.py` before submission.

## Admission evidence

A profile can use `status: listed` only when it is inspectable, installable, and reproducible from its source repository. Its profile page must include nonempty sections named:

- `## Install`
- `## Positive path`
- `## Boundary / failure case`
- `## Safety notes`
- `## Last-reviewed evidence`

The positive path should name the clean-install and smoke steps. The boundary case should show a safe stop or expected failure, not merely restate the happy path. Last-reviewed evidence must state what was checked and when. `seed` and `candidate` entries are not admitted distributions; document their current blocking gap instead.

## Safety requirements

The distribution must not include:

- `.env`
- `auth.json`
- `memories/`
- `sessions/`
- `state.db`, `state.db-shm`, `state.db-wal`
- other runtime databases such as `hermes_state.db` and `response_store.db*`
- runtime process/lock files such as `gateway.pid`, `gateway_state.json`, `processes.json`, and `auth.lock`
- `logs/`
- `workspace/`
- `plans/`
- `home/`
- caches and generated output such as `cache/`, `*_cache/`, `browser_screenshots/`, `checkpoints/`, `sandboxes/`, and `backups/`
- `local/`

Cron jobs must be disclosed. They should not be auto-enabled without user review.

## Review process

1. Inspect repo tree.
2. Read `distribution.yaml`, `README.md`, `SOUL.md`, skills, cron files, and MCP config.
3. Confirm no secrets/user data are present.
4. Install into a clean test profile.
5. Run a smoke prompt.
6. Exercise one documented boundary or failure case.
7. Check listed env vars and cron disclosure.
8. Record the review date and evidence on the profile page.
9. Add profile page under `profiles/`.
10. Add index row in `profiles/index.md`.
11. Add JSON entry in `registry.json`.
12. Run the focused tests and full validator.

## Profile page template

```md
# Profile Name

**Trust level:** Community  
**Status:** Candidate  
**Maintainer:** Name / org  
**Source:** https://github.com/org/repo
**Last reviewed:** YYYY-MM-DD

One-paragraph summary.

## Install

```bash
hermes profile install github.com/org/repo --alias
```

## Included capabilities

- ...

## Current gap

For `seed` or `candidate` entries, state the specific evidence or packaging work still blocking admission. Remove this section when the profile becomes `listed`.

## Positive path

Describe the clean install, inspection, and smoke steps plus the expected result.

## Boundary / failure case

Describe one expected safe stop or failure and how it was verified.

## Required env vars

- `EXAMPLE_API_KEY` — purpose

## Safety notes

- ...

## Last-reviewed evidence

On YYYY-MM-DD, reviewer/name checked ... and observed ...
```
