# Demo Dataset Specification (Stage 7.1)

The demo dataset is the product story, not test data. It is fully offline and deterministic.

## Frozen universe

| Scenario | Failure | Before | After | Improvement |
|---|---|---:|---:|---:|
| `scenario_a_refund_missing` | Missing Refund Artifact | 87 | 2 | 97.7% |
| `scenario_b_policy_drift` | Policy Drift | 386 | 16 | 95.8% |
| `scenario_c_email_mismatch` | Email Delivery Mismatch | 52 | 5 | 90.4% |

## Scenario contract

Every scenario contains a trace, reality artifact, expected claims, expected failures, root cause, recommendation and a fixed version.

## Validation

`python scripts/validate_demo.py` checks the frozen files, file presence and improvement math.
