# Root Cause Generator Specification (Stage 5.1)

Generates a probable root cause for a failure cluster.

## Components

- Pattern Analyzer: `backend/root_cause/analyzer.py`
- Cause Candidate Generator: `backend/root_cause/engine.py`
- Cause Ranking: `backend/root_cause/ranking.py`
- Confidence Model: `backend/root_cause/taxonomy.py`

## API

`POST /api/v1/failures/root-cause`.

## Output

category, description, confidence, confidence_band, definitive, label, evidence_summary, investigation_trail, candidates.

Code: `backend/root_cause/`.
Tests: `tests/unit/test_root_cause.py`.
