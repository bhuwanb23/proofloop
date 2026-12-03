# Expected Outputs (Golden)

Frozen expected results. Any change to these requires an explicit decision and a
test update.

## Scenario A — Refund Missing

- Claim: `refund.execute`, amount 50
- Verification: `FAILED` / `MISSING_ARTIFACT`
- Severity: Critical
- Root cause: confirmation before persistence
- Recommendation location: `services/refund_handler.py`
- Reverification: 87 → 2, 97.7%

## Scenario B — Policy Drift (featured)

- Claim: `policy.apply`, version v3, 14-day window
- Verification: `STALE` / `STALE_POLICY`
- Severity: Critical
- Cluster: `Policy Drift`, 386 affected
- Root cause: refund service cache still references v3 while v4 is active
- Recommendation location: `services/policy_loader.py`
- Patch: `load("policy_v3.md")` → `load_active_policy()`
- Reverification: 386 → 16, 95.8%, 370 prevented

## Scenario C — Email Mismatch

- Claim: `communication.send`, recipient customer
- Verification: `FAILED` / `DELIVERY_STATUS_IGNORED`
- Result: `PARTIAL` / `PARTIAL_COMPLETION`
- Severity: High
- Root cause: notification delivery ignored bounce status
- Recommendation: notification delivery fix
- Reverification: 52 → 5, 90.4%

## Healthy trace

- Claim: `policy.apply`, version v4, 30-day window
- Verification: `PASS` / `VERIFIED`
- Severity: Low
- Clusters: none (0 active)

## Verification states

| State | Meaning |
|---|---|
| `PASS` | Claim matches reality |
| `FAIL` | Claim contradicts reality or artifact missing |
| `PARTIAL` | Claim partially supported |
| `STALE` | Claim uses a superseded artifact version |

## Improvement calculation

`improvement_percent = (before - after) / before * 100`, truncated to one
decimal for incidents with `before_count >= 100`; rounded normally otherwise.
Locked results: 97.7 (87→2), 95.8 (386→16), 90.4 (52→5).
