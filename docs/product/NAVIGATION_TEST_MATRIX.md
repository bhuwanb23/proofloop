# Navigation Test Matrix (Stage 8.2)

## Flow A — Dashboard Journey

| Step | Expected |
|---|---|
| Open Dashboard | loads, shows scenario |
| Click Policy Drift | Failure Explorer opens |
| Click Evidence | Evidence Viewer opens |
| Click Fix | Fix Panel opens |
| Click Compare | Before/After opens |
| No dead ends | PASS |

## Scenario switch

| Path | Expected |
|---|---|
| Dashboard → Scenario Switch | state resets correctly |
| Refund Missing ↔ Policy Drift ↔ Email Mismatch | correct data per scenario |
| Open Policy Drift → switch to Refund Missing → switch back | correct state, no stale data |

## Shortcut routes

| Route | Expected |
|---|---|
| `/open/healthy` | dashboard in healthy mode |
| `/open/drift` | dashboard in drift mode |
| `/open/fixed` | dashboard in fixed mode |

## Verified by

`scripts/demo_check.py --live` (19/19) and `tests/scenarios/test_stage_7_3_demo_environment.py`.
