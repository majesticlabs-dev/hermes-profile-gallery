# Hermes Profile Gallery

Curated installable Hermes profile distributions: complete AI operators packaged as git repositories.

A Hermes profile distribution can include a `SOUL.md`, config defaults, bundled skills, MCP wiring, cron prompts, and documentation. The gallery keeps discovery lightweight: browse a profile, inspect the repo, then install it with one command.

> This is a **gallery**, not a full marketplace yet. No payments, ratings, or opaque ranking. Every listed profile should be inspectable, installable, and clear about trust level and required credentials.

## Quick start

Install a listed profile distribution:

```bash
hermes profile install github.com/majesticlabs-dev/hermes-chief-of-staff --alias
```

Inspect it after installation:

```bash
hermes profile info hermes-chief-of-staff
hermes -p hermes-chief-of-staff skills list
hermes -p hermes-chief-of-staff cron list
```

Update later:

```bash
hermes profile update hermes-chief-of-staff
```

## Featured profiles

| Profile | Trust | Status | What it does | Install |
|---|---|---:|---|---|
| [Chief of Staff](profiles/chief-of-staff.md) | Official | Seed | Intake routing, priority spine, heartbeat reviews, task ledgers, escalation rules, verification gates | `hermes profile install github.com/majesticlabs-dev/hermes-chief-of-staff --alias` |

See the full [Profile Index](profiles/index.md).

## Trust levels

| Level | Meaning |
|---|---|
| **Official** | Maintained by the Hermes/MajesticLabs team or treated as a canonical reference profile. |
| **Verified** | Community profile that passes the gallery checks and has a responsive maintainer. |
| **Community** | Listed profile with clear docs, but not deeply reviewed by maintainers. |
| **Experimental** | Interesting early profile; install only after careful review. |

## Listing requirements

Every listed profile should include:

- `distribution.yaml` manifest
- Clear `README.md`
- Install command
- Required env vars / `.env.EXAMPLE` if credentials are needed
- Included skills, tools, MCP servers, and cron jobs
- Safety notes for cron/tool side effects
- Maintainer and source repo
- Last-reviewed date

Hard exclusions for profile distributions:

- No `.env`
- No `auth.json`
- No memories or sessions
- No `state.db*`
- No logs, caches, local workspace, or user data

## Repository layout

```text
README.md
registry.json
profiles/
  index.md
  chief-of-staff.md
submission-guidelines.md
trust-levels.md
```

## Add a profile

1. Publish the profile distribution repo.
2. Confirm it has `distribution.yaml` and no secrets/user data.
3. Add a page under `profiles/<slug>.md`.
4. Add an entry to `profiles/index.md`.
5. Add the machine-readable entry to `registry.json`.
6. Run the local validation checks below.

## Local validation

```bash
python3 -m json.tool registry.json >/tmp/hermes-profile-gallery-registry.json
python3 - <<'PY'
from pathlib import Path
required = [Path('README.md'), Path('profiles/index.md'), Path('registry.json')]
missing = [str(p) for p in required if not p.exists()]
raise SystemExit(f'Missing required files: {missing}' if missing else 'ok')
PY
```

## Roadmap

- Add 3–5 official reference profile distributions.
- Add lightweight CI for registry schema validation and link checks.
- Add screenshots / demo transcripts for each official profile.
- Add `hermes profile browse` / `hermes profile search` only after the gallery has real supply.
- Consider a true marketplace only after third-party profiles and repeated install demand justify moderation, ranking, and monetization.

## Related Hermes docs

- [Profile distributions](https://hermes-agent.nousresearch.com/docs/user-guide/profile-distributions)
- [Profiles](https://hermes-agent.nousresearch.com/docs/user-guide/profiles)
