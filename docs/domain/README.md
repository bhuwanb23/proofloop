# Domain Model

Six entities:

- `VerificationRun` — one analysis session
- `Claim` — an AI assertion
- `Artifact` — reality evidence
- `VerificationResult` — claim vs reality outcome
- `FailureMode` — grouped, ranked failures
- `FixSuggestion` — preview-only fix

Failure taxonomy (6): `MISSING_ARTIFACT`, `WRONG_ARTIFACT`, `PARTIAL_COMPLETION`,
`POLICY_MISMATCH`, `STATE_DRIFT`, `STALE_ARTIFACT`.

Severity: `Impact x Frequency x Blast Radius` (each 1-10).
Bands: Critical >= 400, High >= 200, Medium >= 80, Low < 80.

Claim ontology: [`CLAIM_ONTOLOGY.md`](./CLAIM_ONTOLOGY.md).

Full spec: [`hackathon/plans/stage-1/DOMAIN_MODEL.md`](../../hackathon/plans/stage-1/DOMAIN_MODEL.md).
Code: `backend/models/entities.py`, `backend/core/taxonomy.py`, `backend/core/severity.py`.
