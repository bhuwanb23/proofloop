# Test Data Matrix

Coverage of every scenario by test group.

| Scenario | A Claim | B Connector | C Verify | D Failure | E Severity | F Cluster | G Evidence | H Root Cause | I Fix | J Reverify |
|---|---|---|---|---|---|---|---|---|---|---|
| Refund Missing | yes | yes (Stripe) | yes | yes | yes (Critical) | yes | yes | yes | yes | yes (97.7) |
| Policy Drift | yes | yes (Policy) | yes | yes | yes (Critical) | yes | yes | yes | yes | yes (95.8) |
| Email Mismatch | yes | yes (Git) | yes | yes | yes (High) | yes | yes | yes | yes | yes (90.4) |
| Healthy | yes | yes (Policy) | yes (PASS) | none | yes (Low) | none | n/a | n/a | n/a | n/a |
| Wrong amount | yes | yes (Stripe) | yes (PARTIAL) | yes | yes | yes | yes | yes | yes | n/a |
| Wrong file | yes | yes (Git) | yes (FAIL) | yes | yes (High/Medium) | yes | yes | yes | yes | n/a |
| Missing policy | yes | yes (Policy) | yes (FAIL) | yes | yes | yes | yes | yes | yes | n/a |
| Multi-claim trace | yes (3 claims) | yes | yes | yes | yes | yes | yes | yes | yes | n/a |

## Connector coverage

| Connector | Scenarios | Deterministic | Offline |
|---|---|---|---|
| Stripe | Refund Missing, wrong amount, pending | yes | yes (fixtures) |
| Policy | Policy Drift, wrong decision, missing | yes | yes |
| Git | Email Mismatch, wrong file, missing commit | yes | yes |

## Claim types covered

`refund.execute`, `policy.apply`, `policy.validate`, `communication.send`,
`code.change`. Every type has at least one PASS and one FAIL scenario.
