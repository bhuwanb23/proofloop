# Demo Golden Path — Stage 8.4 (The Only Workflow Showcased)

## The One Flow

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

This is the only workflow showcased in the demo. Everything else is support or
backup.

## Step-by-Step

1. **Customer Complaint** — A customer reports a wrong refund policy applied.
2. **Policy Drift Found** — Dashboard surfaces "Policy Drift", 386 affected
   customers, Critical severity.
3. **Evidence Shown** — Evidence Viewer displays Claim → Artifact → Diff
   (policy v3 → v4).
4. **Root Cause Found** — Root cause panel names `policy_loader.py` and the
   stale policy reference.
5. **Fix Suggested** — Fix Panel shows the recommended fix, location, and prompt.
6. **386 → 16** — Before/After View shows the reduction after the fix.
7. **95.8% Improvement** — Reverification confirms the fix worked.

## Screens (in order)

1. Dashboard
2. Failure Explorer
3. Evidence Viewer
4. Fix Panel
5. Before/After View

## Locked Numbers

- Before: 386 affected customers
- After: 16 affected customers
- Improvement: 95.8%
- Prevented: 370

## Rules

- One story only: Policy Drift.
- No architecture shown.
- No secondary charts, trend widgets, or extra graphs.
- Raw JSON hidden by default.
- Maximum one primary fix shown.
- Confidence shown as summary only (no formulas).
