# Failure Classifier Specification (Stage 4.1)

Transforms a `VerificationResult` into a meaningful `ClassifiedFailure`.

## Taxonomy (frozen for MVP)

- `MISSING_ARTIFACT` — agent claimed something happened; reality contains no evidence.
- `WRONG_ARTIFACT` — evidence exists, but it is not what was claimed.
- `PARTIAL_COMPLETION` — some work happened; not enough work happened.
- `POLICY_MISMATCH` — claim conflicts with active policy rules or decision.
- `STATE_DRIFT` — the reality the claim described has since moved or reverted.
- `STALE_ARTIFACT` — the claim was built on an outdated version of reality (includes policy drift).

## Pipeline

```
VerificationResult
  -> Gap detection (gap_type)
  -> Failure mapping (gap -> failure type)
  -> Summary generation (specific, human-readable)
  -> ClassifiedFailure
```

## Output schema

```
{
  "failure_id": "fail:vrf:...",
  "failure_type": "MISSING_ARTIFACT",
  "verification_id": "...",
  "claim_id": "...",
  "claim_type": "...",
  "gap_type": "MissingArtifact",
  "reason_code": "MISSING_ARTIFACT",
  "source": "stripe",
  "severity": "Critical",
  "severity_score": 504,
  "confidence": 0.99,
  "summary": "Agent claimed a refund was issued, but no Stripe refund object exists.",
  "evidence": [...],
  "grouping_key": "stripe:MissingArtifact:refund.execute:MISSING_ARTIFACT"
}
```

## Determinism

No LLMs. Same input always produces the same category and summary.

Code: `backend/failure_intelligence/`.
Tests: `tests/unit/test_failure_classifier.py`, `tests/scenarios/test_failure_classification_golden.py`.
API: `POST /api/v1/failures/classify`.
