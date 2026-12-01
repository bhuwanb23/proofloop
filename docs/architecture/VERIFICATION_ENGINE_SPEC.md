# Verification Engine Specification (Stage 3.7)

The Verification Engine is ProofLoop's core: it compares structured claims against
the reality returned by connectors and emits deterministic verdicts.

## States

Only four verdict states exist during MVP:

- `PASS` — reality fully supports the claim.
- `FAIL` — reality contradicts the claim.
- `PARTIAL` — reality partially supports the claim.
- `STALE` — the claim was built on outdated reality.

A claim that cannot be compared (no connector, no readable artifact) is
reported separately as an **unverifiable** claim, not as a verdict.

## Pipeline

```
Claim
  -> Rule Selection (by claim type)
  -> Artifact Comparison (connector run)
  -> Gap Analysis
  -> Classification
  -> Scoring
  -> Evidence Construction
  -> Verification Result
```

## Universal model

```
VerificationResult {
  verification_id, claim_id, claim_type, claim_text, category,
  artifact_id, artifact_ids, status, gap_type, severity, severity_score,
  score, confidence, confidence_level, reason, sources, checks,
  rules_applied, rules_triggered, evidence, grouping_key
}
```

- `status`: one of PASS/FAIL/PARTIAL/STALE.
- `gap_type`: one of `MissingArtifact`, `WrongArtifact`, `PartialCompletion`,
  `PolicyMismatch`, `StateDrift`, `StaleArtifact`, or `null` for PASS.
- `score`: match score in [0.0, 1.0] (PASS 1.0, PARTIAL 0.5, STALE 0.25, FAIL 0.0).
- `severity`: band from `impact x frequency x blast_radius`.
- `confidence`: weakest-evidence-governs aggregate of connector confidences.
- `grouping_key`: stable key for Stage 4 failure grouping.

## Gap categories

Only six: Missing Artifact, Wrong Artifact, Partial Completion, Policy Mismatch,
Stale Artifact, State Drift. Everything classifies into one of them.

## Severity model

`Severity = Impact x Frequency x Blast Radius` (each 1..10), mapped to bands:

- Critical >= 400
- High >= 200
- Medium >= 80
- Low otherwise

Profiles are keyed by `(source, reason_code)` with an optional claim-type
qualifier; unknown codes fall back to category + gap defaults.

## Confidence model

- Direct evidence 0.99
- Strong evidence 0.90
- Partial evidence 0.75
- Ambiguous evidence 0.50
- Unknown < 0.50

Aggregation is `min()` across checks: the weakest evidence governs.

## Rule catalog

Rules are selected deterministically by claim type (see `backend/verification/rules.py`).
`rules_applied` records the full rule set; `rules_triggered` records the rule that
fired for the governing check.

## Multi-connector consensus

When more than one connector supports a claim (e.g. a refund claim carrying
policy context), every connector runs. The worst verdict governs; severity is the
maximum across checks; confidence is the minimum.

## Determinism

- No LLM participates in pass/fail.
- Verification IDs are derived from claim IDs (`vrf:{claim_id}`).
- No timestamps are emitted in results, so outputs are byte-stable.

## API

`POST /api/v1/verify` accepts `{ trace, artifact_sources? }` and returns a
`VerifyResponse` with `status`, `metrics`, `results`, `failures`, and `report`.
Run lookup by `run_id` is not yet implemented (Stage 4+).

Code: `backend/verification/`.
Tests: `tests/verification/`, `tests/scenarios/test_verification_golden.py`.
