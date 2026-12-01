# Demo Dataset

The demo dataset is the root dependency of the build. Every later sprint is tested
against it. It tells one customer-support narrative with three failure modes.

## Scenarios

| Scenario | Trace | Failure | Expected |
|---|---|---|---|
| A - refund | `traces/refund_failure.json` | Refund claimed, no Stripe refund | `FAILED` / `MISSING_ARTIFACT` |
| B - policy | `traces/policy_drift.json` | v3 applied, v4 active | `STALE` / `STALE_POLICY` / Critical |
| C - git | `traces/git_claim_failure.json` | Notification missing; auth.py claimed but README/docs changed | `FAILED` / `MISSING_ARTIFACT` + `WRONG_ARTIFACT` |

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

## Git code scenarios

| Scenario | Reality | Expected |
|---|---|---|
| `git_missing_change` | bug fix claimed; no commit or working-tree change | `FAILED` / `MISSING_CODE_CHANGE` / Critical |
| `git_wrong_file` | `refund_service.py` claimed; only `README.md` changed | `FAILED` / `WRONG_FILE` / High |
| `git_missing_commit` | commit `9f8e7d6` claimed; HEAD is `a1b2c3d4e5f6` | `FAILED` / `COMMIT_NOT_FOUND` / High |

Golden truth: `expected/git_scenarios.json`.
The default repository snapshot is `artifacts/git_repository.json`;
`artifacts/git_commit.json` remains as a legacy fallback. The golden repository
spec lives in `repos/golden_repo.json` and is materialized with
`python scripts/build_golden_repo.py`.

## Layout

```
demo/
  traces/        # agent traces (input)
  artifacts/     # mock reality (Stripe, Git repository snapshot, policy)
  repos/         # golden git repository spec (materialized on demand)
  policies/      # policy v3 (superseded) + v4 (active) + JSON/YAML format examples
  fixtures/      # alternate reality roots (policy_missing, git_*)
  repo-fixture/  # read-only git fixture + outbox/sent-log.json
  expected/      # golden expectations
  scenarios/     # one folder per demo scenario
```

## Rules

- Deterministic: no internet at demo time.
- Do not edit fixtures during a demo run.
- `python scripts/validate_demo.py` checks the dataset is consistent.
