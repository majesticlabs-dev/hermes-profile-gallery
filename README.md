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

### Admission rule

`listed` means more than “interesting.” Before admission, maintainers must be able to inspect the source, install it into a clean profile, and reproduce the documented behavior. The profile page must record:

- a positive install-and-smoke path
- at least one boundary or failure case
- safety notes for credentials, tools, MCP servers, and cron side effects
- a last-reviewed date and concrete review evidence

`seed` and `candidate` entries are pre-admission references. They must state the blocking gap and must not be presented as validated distributions. The current Chief of Staff entry remains a **seed** because its source repo does not yet contain `distribution.yaml`.

Hard exclusions for profile distributions:

- No `.env`
- No `auth.json`
- No memories or sessions
- No runtime databases, process state, or lock files (`state.db*`, `hermes_state.db`, `response_store.db*`, `gateway*.json`, `*.pid`, `auth.lock`)
- No logs, caches, generated output, backups, local workspace, or user data

## Repository layout

```text
README.md
registry.json
profiles/
  index.md
  chief-of-staff.md
scripts/
  validate.py
tests/
  test_validate.py
LICENSES/
  Apache-2.0.txt
submission-guidelines.md
trust-levels.md
THIRD_PARTY_NOTICES.md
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
python3 -B -m unittest tests/test_validate.py -v
python3 -B scripts/validate.py
```

The dependency-free validator enforces the exact registry fields and their profile-page metadata, admission evidence for `listed` entries, local Markdown targets, forbidden private/generated artifacts, and common secret patterns.

## Roadmap

- Add 3–5 official reference profile distributions.
- Run the local validator in lightweight CI.
- Add screenshots / demo transcripts for each official profile.
- Add `hermes profile browse` / `hermes profile search` only after the gallery has real supply.
- Consider a true marketplace only after third-party profiles and repeated install demand justify moderation, ranking, and monetization.

## Related Hermes docs

- [Profile distributions](https://hermes-agent.nousresearch.com/docs/user-guide/profile-distributions)
- [Profiles](https://hermes-agent.nousresearch.com/docs/user-guide/profiles)
