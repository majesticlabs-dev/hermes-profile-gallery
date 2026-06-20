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
- Last-reviewed date

## Safety requirements

The distribution must not include:

- `.env`
- `auth.json`
- `memories/`
- `sessions/`
- `state.db`, `state.db-shm`, `state.db-wal`
- `logs/`
- `workspace/`
- `plans/`
- `home/`
- `*_cache/`
- `local/`

Cron jobs must be disclosed. They should not be auto-enabled without user review.

## Review process

1. Inspect repo tree.
2. Read `distribution.yaml`, `README.md`, `SOUL.md`, skills, cron files, and MCP config.
3. Confirm no secrets/user data are present.
4. Install into a clean test profile.
5. Run a smoke prompt.
6. Check listed env vars and cron disclosure.
7. Add profile page under `profiles/`.
8. Add index row in `profiles/index.md`.
9. Add JSON entry in `registry.json`.

## Profile page template

```md
# Profile Name

**Trust level:** Community  
**Status:** Candidate  
**Maintainer:** Name / org  
**Source:** https://github.com/org/repo

One-paragraph summary.

## Install

```bash
hermes profile install github.com/org/repo --alias
```

## Included capabilities

- ...

## Required env vars

- `EXAMPLE_API_KEY` — purpose

## Safety notes

- ...
```
