# MVP Lock — Stage 8.4 (Final Frozen Scope)

## Status

**FROZEN.** Scope is officially locked for the hackathon submission. No new
features may be added. Only bug fixes and documentation are permitted.

## Locked Product

ProofLoop is a **reality-verification layer for AI systems**. It verifies AI
claims against reality, finds failures before customers do, and proves fixes work.

## Golden Path (the only workflow showcased)

```
Customer Complaint → Policy Drift Found → Evidence Shown → Root Cause Found
→ Fix Suggested → 386 → 16 → 95.8% Improvement
```

## Locked Features (KEEP)

- Dashboard
- Failure Explorer
- Evidence Viewer
- Fix Panel
- Before/After View
- Policy Drift Scenario
- Claim → Artifact → Diff
- Reverification

## Locked Scenarios

- Primary: Policy Drift (386 → 16, 95.8%, 370 prevented)
- Backup: Refund Missing (87 → 2, 97.7%)
- Backup: Email Mismatch (52 → 5, 90.4%)

## Locked Numbers (never change)

- Refund Missing: 87 → 2 / 97.7%
- Policy Drift: 386 → 16 / 95.8% / 370 prevented
- Email Mismatch: 52 → 5 / 90.4%
- Total prevented: 519

## Locked Connectors

Stripe, Git, Policy. Email verification is Git-backed via committed
`email_log.json`. No additional connectors in MVP.

## Locked Claim Ontology

financial, communication, policy, code.

## Locked Demo

- 150 seconds, hard limit 180 seconds
- One story: Policy Drift
- No architecture shown
- Starts from `docker compose up` only, offline, under 30s startup
- Five screenshots only (see `SCREEN_REDUCTION_REPORT.md`)

## Hidden (kept in code, not in demo)

Refund Missing Scenario, Email Mismatch Scenario, Advanced Filtering, Search,
Multiple Personas, Confidence Details (summary only), Audit History, Export Features.

## Deferred to V2 (see `V2_BACKLOG.md`)

Database Connector, Slack Connector, Webhook Connector, Email Provider
Integrations, Auto-Apply Fixes, PR Generation, Trace Explorer, Raw Log Viewer,
Span Waterfall Views, Token Usage Analytics, Connector Health Dashboard, Settings
Pages, User Profiles, Multi-Tenancy, Authentication (full), Dark Mode Toggle,
Notification System, Audit History (surface), Export Features (surface).

## Change Control

Any change to this lock requires a documented justification and re-running of
the full validation suite (`python scripts/validate_demo.py`, full pytest suite,
`npm run build`). Scope is frozen as of Stage 8.4.
