# Trust Levels

The profile gallery is intentionally conservative. A Hermes profile can contain powerful instructions, skills, cron jobs, tool defaults, and MCP wiring. Trust labels help users decide how much review is needed before install.

## Official

Maintained by Hermes/MajesticLabs or treated as a canonical reference profile.

Requirements for an admitted (`listed`) official profile:

- Maintained source repo
- `distribution.yaml`
- Clear README and install/update commands
- No secrets/user data
- Smoke install verified
- Cron/tool side effects documented
- Maintainer accepts issues or PRs

An official **seed** may be shown as a clearly labeled reference before it meets these admission requirements. Trust identifies provenance; status identifies validation maturity.

## Verified

Community profile that has passed gallery review.

Requirements:

- Meets baseline listing requirements
- Maintainer identity is clear
- Smoke install verified by gallery maintainers
- Docs disclose env vars, tools, MCP, and cron jobs
- No unresolved safety concerns

## Community

Listed community profile with clear docs, but not deeply reviewed.

Requirements:

- Public or accessible source repo
- Install command works in principle
- No obvious secrets/user data
- Clear maintainer and purpose

## Experimental

Early, niche, or high-change profile. Install only after careful review.

Allowed when:

- The profile demonstrates an interesting pattern
- Risks are clearly labeled
- It is not presented as production-ready

## Non-listable

A profile should not be listed if it:

- Ships `.env`, `auth.json`, memories, sessions, state DBs, logs, or caches
- Hides tool/MCP/cron side effects
- Requires broad permissions without explanation
- Has no maintainer or source repo
- Cannot be inspected before install
