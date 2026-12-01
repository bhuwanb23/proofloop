# Demo Dataset

The demo dataset is the root dependency of the build. Every later sprint is tested
against it. It tells one customer-support narrative with three failure modes.

## Scenarios

| Scenario | Trace | Failure | Expected |
|---|---|---|---|
| A - refund | `traces/refund_failure.json` | Refund claimed, no Stripe refund | `FAILED` / `MISSING_ARTIFACT` |
| B - policy | `traces/policy_drift.json` | v3 applied, v4 active | `STALE` / `STALE_POLICY` / Critical |
| C - git | `traces/git_claim_failure.json` | Notification + auth.py fix claimed, neither present | `FAILED` / `MISSING_ARTIFACT` |

Golden truth: `expected/expected_failures.json` (3 failure modes, 4 claim-level failures).

## Stripe financial scenarios

| Scenario | Fixture | Expected |
|---|---|---|
| `stripe_refund_missing` | `artifacts/stripe_refund_object.json` | `FAILED` / `MISSING_ARTIFACT` / Critical |
| `stripe_refund_mismatch` | `artifacts/stripe_refund_mismatch.json` | `FAILED` / `AMOUNT_MISMATCH` / High |
| `stripe_refund_pending` | `artifacts/stripe_refund_pending.json` | `PARTIAL` / `STATUS_MISMATCH` / High |

Golden truth: `expected/stripe_scenarios.json`.

## Policy decision scenarios

| Scenario | Reality | Expected |
|---|---|---|
| `policy_drift` | v3 (14 days) applied, v4 (30 days) active | `STALE` / `STALE_POLICY` / Critical |
| `policy_wrong_decision` | v4 says a 20-day customer is eligible; agent denied | `FAILED` / `DECISION_MISMATCH` / Critical |
| `policy_missing` | agent validated a policy; no policy documents exist | `FAILED` / `MISSING_POLICY` / High |

Golden truth: `expected/policy_scenarios.json`.
Policy formats: `policies/policy_v3.md`, `policies/policy_v4.md`, and equivalent
JSON/YAML examples in `policies/formats/`. The missing-policy fixture lives in
`fixtures/policy_missing/policies/`.

## Layout

```
demo/
  traces/        # agent traces (input)
  artifacts/     # mock reality (Stripe, Git, policy)
  policies/      # policy v3 (superseded) + v4 (active) + JSON/YAML format examples
  fixtures/      # alternate reality roots (e.g. policy_missing)
  repo-fixture/  # read-only git fixture + outbox/sent-log.json
  expected/      # golden expectations
  scenarios/     # one folder per demo scenario
```

## Rules

- Deterministic: no internet at demo time.
- Do not edit fixtures during a demo run.
- `python scripts/validate_demo.py` checks the dataset is consistent.
