# Chief of Staff

**Trust level:** Official  
**Status:** Seed / reference profile candidate  
**Maintainer:** MajesticLabs  
**Source:** https://github.com/majesticlabs-dev/hermes-chief-of-staff
**Last reviewed:** 2026-06-19

Install a Hermes-native Chief of Staff operator: intake routing, priority spine, auto-resolution policy, heartbeat reviews, task ledgers, meeting ingestion, escalation rules, model-routing discipline, and verification gates.

## Install

```bash
hermes profile install github.com/majesticlabs-dev/hermes-chief-of-staff --alias
```

## Inspect after install

```bash
hermes profile info hermes-chief-of-staff
hermes -p hermes-chief-of-staff skills list
hermes -p hermes-chief-of-staff cron list
```

## Update

```bash
hermes profile update hermes-chief-of-staff
```

## Included capabilities

- Persistent Chief of Staff context spine
- Priority map and active task ledger
- Completed-work ledger
- Intake taxonomy
- Smallest-existing-mechanism resolver
- Daily / weekly heartbeat prompts
- Meeting-ingestion workflow
- Escalation policy
- Verification gates
- Cost-aware model routing guidance
- Bundled skills:
  - `hermes-chief-of-staff`
  - `context-router`

## Best for

- Founders who want one persistent operator to protect priorities
- Teams experimenting with Hermes as an operating harness
- Users who need a concrete reference profile distribution, not a loose skill list

## Safety notes

- Review the profile repo before running it.
- Review any bundled cron jobs before enabling them.
- Do not add API keys or user data to the distribution repo.
- Treat the profile as an operator scaffold: adapt priorities and ledgers to your own environment.

## Current gap

The existing repo is a strong starter kit, but it should be upgraded into a first-class profile distribution by adding:

- `distribution.yaml`
- install-first README copy
- `.env.EXAMPLE` if any env vars become required
- smoke-install verification notes

Until then, this gallery lists it as a seed/reference candidate rather than a fully polished distribution.

## Last-reviewed evidence

The gallery record dated 2026-06-19 documents an inspectable starter kit and the missing `distribution.yaml`. It does not claim a clean distribution install or reproducible smoke result; those remain admission blockers.
