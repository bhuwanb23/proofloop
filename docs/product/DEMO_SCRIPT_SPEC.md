# Demo Script Specification (Stage 7.2)

The demo is a competition performance, not a product tour. Judges should leave
remembering one sentence: **ProofLoop catches AI failures before customers do.**

The canonical, machine-readable script is `demo/script/demo_script.json`. This
document is the readable version of the same script. If the two disagree, the
JSON wins, because `scripts/validate_demo.py` and the Stage 7.2 tests enforce it.

## Timing lock

| Section | Duration | Goal |
|---|---:|---|
| Hook | 0–20s | Create pain |
| Problem Discovery | 20–45s | Show hidden failure |
| Investigation | 45–90s | Show proof |
| Fix | 90–120s | Show action |
| Reverification | 120–140s | Show outcome |
| Closing | 140–150s | Deliver memorable line |

Total: **150 seconds**. Hard limit: **180 seconds**. Never exceed it.

## Screen order

Nothing else appears on screen.

1. Customer Complaint (prop)
2. Dashboard (`/`)
3. Failure Explorer (`/failures/[cluster_id]`)
4. Evidence Viewer (`/evidence/[cluster_id]`)
5. Fix Panel (`/fixes/[cluster_id]`)
6. Before/After View (`/before-after/[cluster_id]`)

## Act 1 — The Hook (0–20s)

No dashboard. No architecture. No introduction slide. Start with pain.

> **0s** Your AI support agent handles thousands of customer requests every day.
>
> **4s** Everything looks healthy. Success rate is 97%.
>
> **8s** Then a customer sends this.

Show the email:

> "I was told refunds are only available for 14 days, but your policy says 30."

Pause 2 seconds.

> **14s** The customer found the failure first. That's the problem.

## Act 2 — Reveal the Hidden Failure (20–45s)

Switch to the Dashboard and show only:

- Policy Drift
- 386 Customers Affected
- Critical
- 98% Confidence

> **20s** ProofLoop analyzes AI actions and verifies them against reality.
>
> **26s** It immediately detected a critical failure mode affecting 386 customers.
>
> **33s** Policy Drift.

Point at the failure mode. Do not explain the UI. Do not say "this button",
"this component" or "this architecture".

## Act 3 — Prove It (45–90s)

Open the Failure Explorer, then the Evidence Viewer.

> **45s** The agent believed it was using Policy Version 3.
>
> **53s** Reality had already moved to Policy Version 4.
>
> **61s** ProofLoop doesn't trust the AI. It verifies the claim against real artifacts.

Pause. Show the evidence:

- Claim: Refund approved using Policy v3
- Reality: Policy v4 active
- Diff: v3 → v4
- `policy_v4.md`, Effective Date: Nov 15

> **74s** policy_v4.md. Effective November 15.
>
> **81s** 386 matching failures.

## Act 4 — Explain and Fix (90–120s)

Open the Fix Panel. Keep moving; do not stay here.

> **90s** ProofLoop identifies the most likely root cause.
>
> **97s** refund-service still references policy_v3.md.
>
> **104s** Recommended fix: update the policy loader.
>
> **110s** Suggested file: services/policy_loader.py.
>
> **114s** Copy the prompt for Claude Code. A remediation plan ready for an AI coding assistant.

## Act 5 — The Magic Moment (120–140s)

Open the Before/After View. Pause first; do not speak immediately.

Let the judges see:

- 386 → 16
- 95.8% Improvement
- 370 Customer Failures Prevented

> **124s** After the fix, ProofLoop re-runs verification and confirms the outcome.
>
> **131s** The failure mode dropped from 386 affected customers to 16.

## Act 6 — Closing Statement (140–150s)

The final screen stays visible. Do not switch screens. Do not open code. Do not
show architecture.

> **140s** AI systems don't fail when they crash.
>
> **144s** They fail when they confidently tell you something happened that never did.
>
> **147s** ProofLoop catches AI failures before your customers do.

Stop. End the demo. No additional explanation.

## Never show

API docs, FastAPI, database, folder structure, JSON payloads, GitHub repository,
architecture diagrams, logs, trace trees, raw connectors.

## Locked numbers

One story: Policy Drift. One hero failure: 386 customers. One improvement:
386 → 16, 95.8%, 370 customer failures prevented. The supporting stories
(87 → 2, 97.7% and 52 → 5, 90.4%) stay out of the 150-second performance.

## Demo KPI

Ask at the end: *Can a judge explain ProofLoop in one sentence?*

Desired answer: *It finds AI mistakes before customers do, shows why they
happened, and proves the fix worked.*

## Exit criteria

- Demo is exactly 150 seconds
- One story (Policy Drift)
- One hero failure (386 customers)
- One root cause
- One fix
- One improvement metric (95.8%)
- One memorable closing line
- No architecture shown
- No technical implementation shown
- Product value understood in under 30 seconds
- Judges can repeat the value proposition afterward

## Validation

`python scripts/validate_demo.py` checks the timing lock, the screen order, the
frozen numbers and the closing line. The Stage 7.2 golden tests in
`tests/scenarios/test_stage_7_2_demo_script.py` enforce the same contract.
