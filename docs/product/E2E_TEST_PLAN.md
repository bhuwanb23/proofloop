# E2E Test Plan (Stage 8.2)

Stage 8.1 validated parts. Stage 8.2 validates the whole product as one system,
exactly as a real user will use it. No component-only or connector-only tests;
only complete user journeys.

## System Under Test (SUT)

Full stack simultaneously: Frontend (Next.js), Backend (FastAPI), SQLite, Claim
Engine, Connectors (Stripe, Policy, Git), Verification Engine, Failure
Intelligence, Fix Intelligence, Reverification. Everything enabled.

## Pipeline under test

Trace → Claim Extraction → Artifact Verification → Failure Classification →
Severity Ranking → Failure Clustering → Evidence Generation → Root Cause
Generation → Fix Recommendation → Reverification → Improvement Report.

## Master E2E scenarios (three golden paths)

1. Refund Missing (financial verification flow).
2. Policy Drift (flagship — complete value proposition).
3. Email Mismatch (communication verification).

These are the same stories used in the demo and in Stage 8.1.

## Test layers

1. Pipeline E2E — programmatic full pipeline per scenario (automated).
2. Frontend workflow — Dashboard → Explorer → Evidence → Fix → Before/After via
   the live UI (`demo_check.py --live`).
3. Navigation — every navigation path, no dead ends.
4. State management — switching scenarios preserves correct state.
5. Cross-layer consistency — same number everywhere.
6. Database — runs/claims/failures/recommendations/reverification stored, no
   orphans.
7. Performance — every screen <1s, full scenario <5s.
8. Chaos — delete artifact, delete policy, corrupt trace; no crashes.
9. Demo rehearsal — full 150-second script.
10. Human validation — 3 people, memorability question.
11. Regression — golden outputs 87→2, 386→16, 52→5 unchanged.

## Acceptance

See `GO_NO_GO_REPORT.md`. Exit criteria in the Stage 8.2 spec.
