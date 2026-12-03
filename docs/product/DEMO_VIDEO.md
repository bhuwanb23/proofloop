# Demo Video Spec — Stage 9.3 (2–3 Minutes)

## Goal

The demo video is the single most important submission asset. Assume
Video = Product. Tell one story:

```
Customers discover AI failures first.
   ↓
ProofLoop discovers them first.
   ↓
ProofLoop finds the cause.
   ↓
ProofLoop recommends a fix.
   ↓
ProofLoop proves the fix worked.
```

## Duration

- Target: 2 minutes 30 seconds
- Maximum: 3 minutes
- Ideal: 150 seconds (exactly matches demo script)

## Structure

| Section | Duration |
|---|---|
| Hook | 20s |
| Problem Discovery | 25s |
| Evidence | 45s |
| Fix | 30s |
| Outcome | 20s |
| Closing | 10s |

### Opening (0-20s)
Show customer complaint email: "You told me refunds are only available for 14
days, but your policy says 30." Narration: "Most AI failures aren't
discovered by developers. They're discovered by customers. Pause. That's the
problem ProofLoop solves."

### Dashboard (20-45s)
Show 🚨 Policy Drift, 386 Customers, Critical. Narration: "ProofLoop verifies
AI claims against reality and detected a critical Policy Drift issue affecting
386 customers."

### Evidence (45-90s)
Evidence Viewer: Policy v3 → Policy v4. Show Claim, Artifact, Diff. Narration:
"The agent believed it was using policy version 3. Reality had already moved to
version 4. Instead of trusting AI outputs, ProofLoop verifies them against
real-world artifacts."

### Fix (90-120s)
Show Root Cause then Fix Panel: policy_loader.py, Copy Prompt. Narration:
"ProofLoop identifies the root cause and generates a remediation plan."

### Outcome (120-140s)
Show 386 → 16 large centered. 95.8% Improvement. 370 Failures Prevented.
Narration: "After applying the fix, ProofLoop re-runs verification and
measures the outcome."

### Closing (140-150s)
Keep Before/After visible. Narration: "AI systems don't fail when they crash.
They fail when they confidently tell you something happened that never did.
Pause. ProofLoop catches those failures before your customers do." Logo fade out.

## Production Guidelines

- Resolution: 1920×1080
- Frame rate: 30 FPS
- Voice: clear narration, not robotic, not too fast
- Cursor: move slowly, never hunt for buttons
- Zoom: dashboard, evidence, before/after if needed
- Music: optional, very subtle, never louder than narration

## Final Submission Assets

- ✅ 5 Curated Screenshots
- ✅ 150s Demo Script
- ✅ 150s Demo Video (demo/video/demo_backup.mp4)
- ✅ Dashboard Hero Visual
- ✅ Before/After Hero Visual
- ✅ Devpost Gallery

## Files

- Backup video: `demo/video/demo_backup.mp4` (150s)
- Walkthrough PDF: `demo/video/walkthrough.pdf`
- Manifest: `demo/video/manifest.json`
