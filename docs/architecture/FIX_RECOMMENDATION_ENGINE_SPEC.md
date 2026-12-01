# Fix Recommendation Engine Specification (Stage 5.2)

Generates an actionable fix plan (priority, title, location, confidence, prompt, patch preview, verification steps, alternatives) for a root cause.

## API

`POST /api/v1/failures/fix-recommendation`.

Code: `backend/fix_engine/`.
Tests: `tests/unit/test_fix_engine.py`.
