# Failure Details Model (Stage 6.2)

`ExplorerPayload`:
- cluster
- evidence (claim, artifact, diff, summary, confidence)
- root_cause (description, confidence, label, investigation_trail)
- recommendation (title, location, confidence, patch_preview, verification_steps)
- examples (failure_id, claim_id, claim_text, summary, source, confidence)
- timeline (label, count)
- first_seen, last_seen

Frontend types: `frontend/components/explorer/types.ts`.
