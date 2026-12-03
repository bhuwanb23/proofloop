# Demo Modes (Stage 7.3)

The environment ships three presets. All are local, deterministic and driven by
files under `demo/traces/`; none calls an external service.

| Mode | Shortcut | Purpose | State |
|---|---|---|---|
| Healthy | `/open/healthy` | Sales screenshots, "everything is fine" | 0 critical issues, 100% detection confidence |
| Policy Drift | `/open/policy-drift` | Hackathon demo (default) | 386 customers affected, Critical, 98% confidence |
| Post-Fix | `/open/fixed` | Before/After review | 16 customers affected, 95.8% improvement |

Unknown modes fall back to Policy Drift.

## How a mode works

`frontend/lib/demo-modes.ts` maps each mode to a trace pair and an affected
count. The dashboard fetches those local traces and sends them to the backend,
which computes the real claim, failure, cluster, root cause, fix and
reverification output. Nothing is hardcoded in the UI except the demo's affected
counts, which are the frozen Stage 7.1 figures.

| Mode | Trace | After trace | Affected |
|---|---|---|---|
| Healthy | `healthy.json` | `healthy.json` | 0 |
| Drift | `policy_drift.json` | `policy_drift_after.json` | 386 |
| Fixed | `policy_drift.json` | `policy_drift_after.json` | 16 |

The Healthy trace is a compliant refund decision: the agent claims the 30-day
policy and reality is policy v4, so verification returns `PASS` and the dashboard
shows an empty cluster list. The stage tests assert that this stays true.

## Default mode

Policy Drift is the default and the only story in the 150-second script
(Stage 7.2). The healthy and fixed presets exist for screenshots, sales material
and rehearsal — not for improvisation during the performance.

## Personas

`demo/personas/personas.json` holds the three believable operators behind the
scenarios:

| Persona | Team | Owns | Scenario |
|---|---|---|---|
| Maya | Support | Refund decisions and customer replies | Policy Drift |
| Dev | Payments | Stripe refunds and confirmations | Refund Missing |
| Priya | Engineering | Notifications and policy loader | Email Mismatch |

## Flow presets vs. the original shortcut names

The Stage 7.3 brief listed `/open/refund-missing` and `/open/email-mismatch` as
navigation shortcuts for the three datasets. Stage 7.2 locks the performance to a
single story, so the live shortcuts map to the three modes that actually exist in
the UI. The other two datasets remain first-class and validated in
`demo/scenario_a_refund_missing/` and `demo/scenario_c_email_mismatch/`, and the
demo status endpoint reports all three as available.

## Navigation lock

The only path a presenter clicks:

```
Dashboard
    ↓
Policy Drift
    ↓
Evidence
    ↓
Fix
    ↓
Before/After
```

No other path, no improvisation. The `/open/policy-drift` shortcut removes even
the risk of mistyping the dashboard URL.
