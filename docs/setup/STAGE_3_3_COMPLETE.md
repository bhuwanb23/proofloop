# Stage 3.3 — Artifact Connector Framework (Complete)

**Date:** 2026-12-01
**Outcome:** Structured claims now route to real-world evidence through a
connector-agnostic framework.

## Delivered

| Deliverable | Location |
|---|---|
| Universal connector contract + lifecycle | `backend/connectors/base.py` |
| Universal artifact / result schemas | `backend/connectors/schema.py` |
| Connector registry + router | `backend/connectors/registry.py` |
| Fixture loader (offline reality) | `backend/connectors/fixtures.py` |
| Stripe connector | `backend/connectors/stripe.py` |
| Git connector | `backend/connectors/git.py` |
| Policy connector | `backend/connectors/policy.py` |
| Test harness | `backend/connectors/testing.py` |
| Framework docs | `docs/architecture/CONNECTOR_FRAMEWORK.md` |
| Tests | `tests/unit/test_*_connector.py`, `tests/unit/test_connector_registry.py`, `tests/verification/test_connector_contract.py`, `tests/scenarios/test_connector_golden.py` |

## Demo results (trace -> claim -> connector)

| Trace | Claim | Result |
|---|---|---|
| refund | `refund.execute` | `FAILED` / `MISSING_ARTIFACT` — no refund object |
| policy | `policy.apply` | `STALE` / `STALE_ARTIFACT` — v3 used, v4 active |
| git | `email.send` | `FAILED` / `MISSING_ARTIFACT` — no sent-log entry |
| git | `file.modify` | `FAILED` / `MISSING_ARTIFACT` — auth.py not changed |

## Verification evidence

| Check | Command | Result |
|---|---|---|
| Lint | `python -m ruff check backend tests` | ✅ All checks passed |
| Tests | `python -m pytest` | ✅ 107 passed |
| End-to-end demo routing | claim extraction → `default_registry().route_all()` | ✅ 4/4 expected verdicts |

## Acceptance criteria

- [x] Claims automatically route to the correct connector
- [x] Stripe connector can fetch, normalize, verify
- [x] Git connector can fetch, normalize, verify
- [x] Policy connector can fetch, normalize, verify
- [x] All connectors return the identical result schema
- [x] Verification engine remains connector-agnostic
- [x] Connector failures are isolated (UNKNOWN, never crash)
- [x] Normalization hides source-specific formats
- [x] Golden demo datasets pass
- [x] New connectors can be added without changing the verification engine

## Notes / limits

- Connectors are **fixture-backed** for deterministic offline demos. Stages
  3.4–3.6 replace the readers with live Stripe test mode, git commands, and full
  policy parsing; the contract does not change.
- Notification claims are verified through the committed `outbox/sent-log.json`
  via the Git connector, keeping the 3-connector cap.

## Next

Stage 3.4 — Stripe Connector (live test-mode implementation).
