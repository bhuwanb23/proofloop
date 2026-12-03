# Demo Dataset

The demo dataset is the root dependency of the build. Every later sprint is tested
against it. It tells one customer-support narrative with three failure modes.

## Stage 7.1 demo universe

This is the frozen, deterministic product story used for the dashboard, evidence,
fix panel, before/after view and demo video.

| Scenario | Failure | Before | After | Improvement |
|---|---|---:|---:|---:|
| `scenario_a_refund_missing` | Missing Refund Artifact | 87 | 2 | 97.7% |
| `scenario_b_policy_drift` | Policy Drift | 386 | 16 | 95.8% |
| `scenario_c_email_mismatch` | Email Delivery Mismatch | 52 | 5 | 90.4% |

Each scenario folder contains the input trace, reality artifact, expected claims,
expected failures, expected root cause/recommendation and a `fixed_version/`.
The locked top-level story is in `baseline/demo_universe.json` and
`fixed/demo_universe.json`.

**Act 1** — Policy Drift: 386 customers, Critical.  
**Act 2** — Evidence proves policy v3 while v4 is active.  
**Act 3** — Root cause: refund-service loads policy_v3.md.  
**Act 4** — Fix: resolve the active policy version dynamically.  
**Act 5** — Reverification: 386 → 16, 95.8% improvement.

## Stage 7.2 demo script

`script/demo_script.json` is the canonical 150-second performance script. It
locks the six acts, the screen order, the frozen numbers and the closing line.

| Window | Act | Goal |
|---|---|---|
| 0–20s | Hook | Create pain |
| 20–45s | Problem Discovery | Show the hidden failure |
| 45–90s | Investigation | Show proof |
| 90–120s | Fix | Show action |
| 120–140s | Reverification | Show outcome |
| 140–150s | Closing | Deliver the memorable line |

Never exceed 180 seconds. One story only: Policy Drift, 386 customers, one root
cause, one fix, 95.8% improvement. The readable script is
[`docs/product/DEMO_SCRIPT_SPEC.md`](../docs/product/DEMO_SCRIPT_SPEC.md).

## Stage 7.3 demo environment

One command starts the whole system: `docker compose up`. Recovery assets live
under `screenshots/` and `video/`; modes and personas under `datasets/` and
`personas/`. See
[`docs/product/DEMO_ENVIRONMENT_SPEC.md`](../docs/product/DEMO_ENVIRONMENT_SPEC.md),
[`docs/product/DOCKER_SETUP.md`](../docs/product/DOCKER_SETUP.md),
[`docs/product/OFFLINE_MODE.md`](../docs/product/OFFLINE_MODE.md),
[`docs/product/RECOVERY_PLAN.md`](../docs/product/RECOVERY_PLAN.md) and
[`docs/product/DEMO_CHECKLIST.md`](../docs/product/DEMO_CHECKLIST.md).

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
