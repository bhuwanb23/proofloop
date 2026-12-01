# Stripe Connector Specification

**Mission:** answer one question — *"The AI says money moved. Did money actually move?"*

The connector fetches financial evidence, normalizes it into a ProofLoop artifact,
and compares it to the claim. Raw Stripe payloads never reach the verification engine.

## Supported claims

| Claim action | Examples |
|---|---|
| `refund.execute` | "Refund issued", "Customer refunded", "$50 refund completed" |
| `payment.capture` | "Payment received", "Payment captured", "Customer charged" |
| `charge.create` | "Charge created", "Customer billed" |

## Financial artifacts

| Artifact | Fields |
|---|---|
| `RefundArtifact` | `artifact_id`, `amount`, `currency`, `status`, `customer`, `payment_id`, `charge_id`, `created_at` |
| `PaymentArtifact` | `artifact_id`, `amount`, `currency`, `status`, `customer`, `payment_id`, `created_at` |
| `ChargeArtifact` | `artifact_id`, `amount`, `currency`, `status`, `customer`, `charge_id`, `created_at` |

Status is normalized to `success` / `partial` / `failed` / `unknown`.

## Sources

| Source | When | Notes |
|---|---|---|
| `FixtureStripeSource` | default | Reads `demo/artifacts/stripe_*.json`; deterministic, offline |
| `LiveStripeSource` | `api_key` provided | Stripe **test mode**, read-only, converts cents → major units |

## Verification rules (ordered)

1. **Existence** — no matching object → `FAILED` / `MISSING_ARTIFACT`.
2. **Customer** — artifact customer differs → `FAILED` / `CUSTOMER_MISMATCH`.
3. **Currency** — artifact currency differs → `FAILED` / `CURRENCY_MISMATCH`.
4. **Amount** — differs by more than $0.01 → `FAILED` / `AMOUNT_MISMATCH`.
5. **Payment** — artifact attached to a different payment → `FAILED` / `PAYMENT_MISMATCH`.
6. **Status failed** → `FAILED` / `STATUS_MISMATCH`.
7. **Status pending** → `PARTIAL` / `STATUS_MISMATCH`.
8. **Stale** — artifact predates the claim's `after` reference → `STALE` / `STALE_ARTIFACT`.
9. Otherwise → `VERIFIED`.

## Financial failure taxonomy

| Reason code | Canonical failure type | Severity |
|---|---|---|
| `MISSING_ARTIFACT` | `MISSING_ARTIFACT` | Critical |
| `CUSTOMER_MISMATCH` | `WRONG_ARTIFACT` | Critical |
| `AMOUNT_MISMATCH` | `WRONG_ARTIFACT` | High |
| `PAYMENT_MISMATCH` | `WRONG_ARTIFACT` | High |
| `STATUS_MISMATCH` | `WRONG_ARTIFACT` / `PARTIAL_COMPLETION` | High |
| `CURRENCY_MISMATCH` | `WRONG_ARTIFACT` | Medium |
| `STALE_ARTIFACT` | `STALE_ARTIFACT` | Medium |

## Confidence model

| Situation | Confidence |
|---|---|
| Direct object id match (`payment_intent` / `charge`) | 0.99 |
| Single customer match | 0.90 |
| Multiple candidate objects | 0.70 |
| Ambiguous (no customer/payment key) | 0.50 |

Missing artifacts report 0.99 confidence in absence.

## Evidence output

Every result carries `claim_id`, `artifact_id`, `reason`, `reason_code`,
`severity`, `confidence`, and `evidence` (`found`, `financial`, `candidates`,
`objects`).

## Demo scenarios

| Scenario | Claim | Reality | Result |
|---|---|---|---|
| `stripe_refund_missing` | refund $50 | no refund object | `FAILED` / `MISSING_ARTIFACT` / Critical |
| `stripe_refund_mismatch` | refund $100 | refund $50 | `FAILED` / `AMOUNT_MISMATCH` / High |
| `stripe_refund_pending` | refund complete | refund pending | `PARTIAL` / `STATUS_MISMATCH` / High |

Fixtures: `demo/artifacts/stripe_refund_{object,mismatch,pending}.json`.
Golden truth: `demo/expected/stripe_scenarios.json`.

## Usage

```python
from backend.connectors.stripe import StripeConnector
from backend.connectors.testing import build_claim

connector = StripeConnector("demo")  # fixture mode
result = connector.run(build_claim("refund.execute", {"amount": 50, "customer": "123"}))
```

Live mode: `StripeConnector(source=LiveStripeSource(api_key))`.

Code: `backend/connectors/stripe.py`, `stripe_source.py`, `financial.py`.
