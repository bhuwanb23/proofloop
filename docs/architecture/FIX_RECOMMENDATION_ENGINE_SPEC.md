# Fix Recommendation Engine Specification (Stage 5.2)

Generates an actionable fix plan for a root cause.

## Components

- Strategy Selector: `backend/fix_engine/strategy.py`
- Location Discovery: `backend/fix_engine/location.py`
- Patch Generator: `backend/fix_engine/patch.py`
- Verification Plan: `backend/fix_engine/verification.py`
- Ranking: `backend/fix_engine/ranking.py`

## API

`POST /api/v1/failures/fix-recommendation`.

## Output

priority, strategy, title, location, location_confidence, confidence, confidence_band, definitive, label, prompt, patch_preview, patch_label, verification_steps, alternatives.

Code: `backend/fix_engine/`.
Tests: `tests/unit/test_fix_engine.py`.
