# Evidence Builder Specification (Stage 4.4)

Builds an evidence packet (claim, artifact, diff, summary, confidence, levels) for each failure cluster.

## Levels

- Executive: short summary.
- Engineer: claim vs artifact vs diff.
- Raw: identifiers and diff type.

## API

`POST /api/v1/failures/evidence`.

Code: `backend/evidence_builder/`.
Tests: `tests/unit/test_evidence_builder.py`.
