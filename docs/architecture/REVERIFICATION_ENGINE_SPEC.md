# Reverification Engine Specification (Stage 5.3)

Compares baseline vs after verification clusters and produces an improvement report.

## API

`POST /api/v1/reverification/compare`.

Body: `{ "baseline_trace": ..., "after_trace": ... }`.

## Output

cluster, before_count, after_count, improvement_percent, improvement_band, severity_before, severity_after, blast_radius_before, blast_radius_after, status, executive_summary, trend.

Improvement percentages are conservative at scale: when `before_count >= 100`,
the percentage is truncated to one decimal (never rounded up). Smaller incidents
use conventional one-decimal rounding.

Code: `backend/reverification/`.
Tests: `tests/unit/test_reverification.py`, `tests/scenarios/test_stage_7_1_demo_dataset.py`.
