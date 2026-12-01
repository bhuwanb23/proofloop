# Stage 3.4 — Stripe Connector (Complete)

**Date:** 2026-12-01
**Outcome:** Financial claims are now verified against normalized Stripe artifacts.

## Delivered

| Deliverable | Location |
|---|---|
| Stripe connector (full verification engine) | `backend/connectors/stripe.py` |
| Financial artifacts | `backend/connectors/financial.py` |
| Fixture + live Stripe sources | `backend/connectors/stripe_source.py` |
| Connector spec | `docs/architecture/STRIPE_CONNECTOR_SPEC.md` |
| Demo fixtures | `demo/artifacts/stripe_refund_{object,mismatch,pending}.json`, `stripe_payment_object.json`, `stripe_charge_object.json` |
| Golden truth + scenarios | `demo/expected/stripe_scenarios.json`, `demo/scenarios/stripe_*` |
| Tests | `tests/unit/test_stripe_connector.py`, `tests/scenarios/test_stripe_golden.py` |

## Demo scenario results

| Scenario | Claim | Result |
|---|---|---|
| `stripe_refund_missing` | refund $50 | `FAILED` / `MISSING_ARTIFACT` / Critical (0.99) |
| `stripe_refund_mismatch` | refund $100 | `FAILED` / `AMOUNT_MISMATCH` / High (0.90) |
| `stripe_refund_pending` | refund complete | `PARTIAL` / `STATUS_MISMATCH` / High (0.90) |

## Verification evidence

| Check | Command | Result |
|---|---|---|
| Lint | `python -m ruff check backend tests` | ✅ All checks passed |
| Tests | `python -m pytest` | ✅ 121 passed |
| Golden financial scenarios | `tests/scenarios/test_stripe_golden.py` | ✅ 3/3 expected |

## Acceptance criteria

- [x] Refund claims verified
- [x] Payment claims verified
- [x] Charge claims verified
- [x] Missing artifacts detected
- [x] Amount mismatches detected
- [x] Status mismatches detected
- [x] Customer mismatches detected
- [x] Evidence generated
- [x] Confidence scores generated
- [x] Demo financial scenarios pass

## Notes / limits

- Fixtures use **major units** (dollars); `LiveStripeSource` converts Stripe cents.
- Live mode is opt-in via `STRIPE_API_KEY` and is not exercised by tests (no network).
- `reason_code` and `severity` were added to `ConnectorResult`; the universal
  contract test was updated.

## Next

Stage 3.5 — Policy Connector (policy drift / wrong decision verification).
