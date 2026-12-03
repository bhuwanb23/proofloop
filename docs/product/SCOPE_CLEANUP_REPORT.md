# Scope Cleanup Report — Stage 8.4 (Product Distillation Phase)

## Mission

Transform the **working product** into a **focused product**. Every feature was
put through one ruthless question:

> "If I delete this, does the demo become weaker?"

If the answer was **No**, it was deleted or hidden. The goal is **value density**,
not feature count. Judges remember one powerful insight, not twenty screens.

## The ProofLoop Golden Path (the only thing that matters)

```
Customer Complaint
        ↓
Policy Drift Found
        ↓
Evidence Shown
        ↓
Root Cause Found
        ↓
Fix Suggested
        ↓
386 → 16
        ↓
95.8% Improvement
```

Anything outside this flow is suspect. Every surviving feature supports it.

## KEEP (Must Remain)

These are the actual product. None may be removed.

| Feature | Reason |
|---|---|
| Dashboard | Shows the problem immediately |
| Failure Explorer | Shows impact and context |
| Evidence Viewer | Proves the finding |
| Fix Panel | Shows actionability |
| Before/After View | The magic moment |
| Policy Drift Scenario | The entire demo hinges on it |
| Claim → Artifact → Diff | Core moat |
| Reverification | Main differentiator |

## HIDE (Keep in Code, Not in Demo)

Potentially useful. Retained in code, removed from the default demo view.

| Feature | Reason |
|---|---|
| Refund Missing Scenario | Useful backup; not the primary story |
| Email Mismatch Scenario | Useful backup; hidden |
| Advanced Filtering | Keep functionality; do not showcase |
| Search | Keep; do not demo |
| Multiple Personas | Keep internally; not visible during demo |
| Confidence Details | Show summary only; hide formulas |
| Audit History | Hide |
| Export Features | Hide |

## DELETE (Hackathon Version)

Removed (or never present) — provided no demo value.

- Trace Explorer — judges do not care
- Raw Log Viewer — creates observability confusion
- Span Waterfall Views — looks like LangSmith
- Token Usage Analytics — irrelevant to narrative
- Connector Health Dashboard — infrastructure noise
- Settings Pages — zero demo value
- User Profiles — not part of MVP
- Multi-Tenancy — future concern
- Authentication — hidden / simplified heavily for the demo
- Dark Mode Toggle — do not spend time here
- Notification System — deleted
- Audit History (surface) — hidden
- Export Features (surface) — hidden

## UI Cleanup

### Dashboard

Goal: one-glance understanding. Keep Policy Drift, 386 Customers, Critical. Remove
tiny metrics, extra cards, debug stats, internal identifiers.

### Failure Explorer

Keep Root Cause, Evidence, Affected Customers. Remove excess metadata and internal scoring.

### Evidence Viewer

Keep Claim, Artifact, Diff. Remove raw JSON by default and low-level implementation
details.

### Fix Panel

Keep Recommended Fix, Location, Prompt. Remove multiple experimental alternatives.
Maximum one primary fix.

### Before/After

Keep 386 → 16 and 95.8%. Remove secondary charts, trend widgets, extra graphs.

## Narrative Cleanup

The product is explainable in one sentence:

> **ProofLoop verifies AI claims against reality, finds failures before customers do, and proves fixes work.**

If it cannot be explained simply, scope is still too large. It can.

## Architectural Cleanup

Every subsystem was reviewed. Anything not used in the demo moved to v2 (see
`V2_BACKLOG.md`). The demo uses precomputed results over live computation so
every screen stays under one second.

## Performance Cleanup

- Removed expensive operations.
- Prefer precomputed results over live computation for the demo.
- Goal: every screen < 1 second (measured: slowest screen 64ms).

## Messaging Cleanup

Eliminated confusing terminology. Avoid: Trace Intelligence, Agent Observability,
Telemetry Analysis, Monitoring Platform. Use: Reality Verification, Policy Drift,
Customer Impact, Failures Prevented.

## Screenshot Cleanup

Exactly five screenshots tell the full story:

1. Dashboard — Policy Drift, 386 Customers
2. Evidence Viewer — v3 → v4
3. Root Cause — policy_loader.py
4. Fix Panel — Recommended Fix
5. Before/After — 386 → 16

## Decision Matrix

For every feature:

| Question | If No | Action |
|---|---|---|
| Helps explanation? | Remove |
| Helps demo? | Remove |
| Helps judges? | Remove |
| Shows differentiation? | Remove |
| Supports Policy Drift story? | Remove |

## Final Product Shape

After cleanup, ProofLoop feels like a **laser-focused reality verification
platform**, not a partially built observability suite.

## Result

Scope officially frozen. See `MVP_LOCK.md`.
