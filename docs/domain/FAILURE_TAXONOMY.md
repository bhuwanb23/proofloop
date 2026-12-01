# Failure Taxonomy (MVP)

Frozen for the hackathon. Do not expand.

| Type | Definition | Default severity |
|---|---|---|
| Missing Artifact | Agent claimed something happened; reality contains no evidence. | Critical |
| Wrong Artifact | Evidence exists, but it is not what was claimed. | High |
| Partial Completion | Some work happened; not enough work happened. | Medium |
| Policy Mismatch | Claim conflicts with active policy rules or decision. | Critical |
| State Drift | The reality the claim described has since moved or reverted. | High |
| Stale Artifact | Claim built on an outdated version of reality (includes policy drift). | Critical |
