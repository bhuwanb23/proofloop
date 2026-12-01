# Stage 3.2 — Claim Extraction Engine (Complete)

**Date:** 2026-12-01
**Outcome:** Raw agent trace -> structured, verification-ready claims.

## Delivered

| Deliverable | Location |
|---|---|
| Claim ontology (4 categories, 17 actions) | `backend/claim_intelligence/ontology.py`, `docs/domain/CLAIM_ONTOLOGY.md` |
| Claim schema | `backend/claim_intelligence/schema.py` |
| Preprocessing (noise/hedge removal) | `backend/claim_intelligence/preprocessing.py` |
| Candidate detection | `backend/claim_intelligence/detection.py` |
| Classification (rules-first) | `backend/claim_intelligence/classification.py` |
| Entity extraction (text + tool context) | `backend/claim_intelligence/entity_extraction.py` |
| Normalization | `backend/claim_intelligence/normalization.py` |
| Confidence scoring | `backend/claim_intelligence/confidence.py` |
| Validation + dedupe | `backend/claim_intelligence/validation.py` |
| Pipeline orchestrator | `backend/claim_intelligence/pipeline.py` |
| API endpoint | `POST /api/v1/claims/extract` (`backend/api/routes/claims.py`) |
| Golden datasets | `demo/expected/claims/{refund,policy,git}_expected.json` |
| Tests | `tests/unit/test_claim_*.py`, `tests/integration/test_claims_api.py`, `tests/scenarios/test_claim_golden.py` |

## Extracted claims on the demo dataset

| Trace | Claims |
|---|---|
| `refund_failure.json` | `refund.execute` — `{amount: 50, currency: usd, customer: 123}` |
| `policy_drift.json` | `policy.apply` — `{policy_version: v3, window_days: 14}` |
| `git_claim_failure.json` | `email.send` — `{recipient: customer123@example.com, template: refund_confirmation}`; `file.modify` — `{file: auth.py}` |

## Verification evidence

| Check | Command | Result |
|---|---|---|
| Lint | `python -m ruff check backend tests` | ✅ All checks passed |
| Tests | `python -m pytest` | ✅ 77 passed |
| Live API | `POST /api/v1/claims/extract` (uvicorn) | ✅ `200` with `refund.execute` claim |
| Determinism | golden test + repeat run | ✅ identical claim ids and entities |

## Acceptance criteria

- [x] Raw trace produces structured claims
- [x] Refund claims extracted correctly
- [x] Policy claims extracted correctly
- [x] Git claims extracted correctly
- [x] Multiple claims from one trace
- [x] Claims contain entities required for verification
- [x] Confidence scores generated
- [x] Invalid claims rejected (rejected queue)
- [x] Golden tests pass
- [x] Output is deterministic

## Next

Stage 3.3 — Artifact Connector Framework.
