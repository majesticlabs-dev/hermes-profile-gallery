# Profile Index

Browse installable Hermes profile distributions.

## Official / reference profiles

| Profile | Category | Status | Trust | Maintainer | Install |
|---|---|---:|---|---|---|
| [Chief of Staff](chief-of-staff.md) | Operations / executive assistant | Seed | Official | MajesticLabs | `hermes profile install github.com/majesticlabs-dev/hermes-chief-of-staff --alias` |

## Candidate profiles to add next

These are not listed yet because they need actual distribution repos and review.

| Candidate | Why it belongs | Acceptance bar |
|---|---|---|
| Research Analyst | Strong demo for web/docs/source synthesis and recurring research workflows | Installable profile with source-citation discipline, research skill bundle, and no Perplexity dependency by default |
| Code Reviewer | Clear developer value, easy smoke tests, strong marketplace wedge | Installable profile with read-only default posture, severity rubric, test/lint verification gates |
| Support Triage | Concrete operator use case for inbox/ticket workflows | Installable profile with sample ticket workflow, escalation policy, CRM/helpdesk tool boundaries |
| GTM Scout | Useful for founder/operator audience; combines research + outreach/action | Installable profile with buyer-language extraction, lead/source packets, no spam automation |
| Ops Monitor | Demonstrates cron + tools + verification loops | Installable profile with safe no-op defaults, finite alerts, and clear runtime side-effect boundaries |

## Listing checklist

Before a profile graduates into the index:

- [ ] Has a public or accessible git repo
- [ ] Has `distribution.yaml`
- [ ] Has `README.md` with install/update commands
- [ ] Has `.env.EXAMPLE` if env vars are required
- [ ] Declares included skills/tools/MCP/cron jobs
- [ ] Declares trust level and maintainer
- [ ] Has no secrets, memories, sessions, logs, caches, or state DB files
- [ ] Installs into a clean test profile
- [ ] Smoke prompt runs successfully
- [ ] Documents a positive path and a boundary/failure case
- [ ] Records dated review evidence
- [ ] Cron jobs are disclosed and not auto-enabled
