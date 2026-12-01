# Root Cause Generator Specification (Stage 5.1)

Generates a probable root cause for a failure cluster.

## API

`POST /api/v1/failures/root-cause`.

## Output

category, description, confidence, confidence_band, evidence_summary, investigation_trail, candidates.

Code: `backend/root_cause/`.
Tests: `tests/unit/test_root_cause.py`.
