# Messaging Fixes (Stage 8.3)

Changes made to messaging, pitch, and demo flow as a result of the 30-second
comprehension test. Every change is logged with the confusion it resolved and
the retest result.

## Baseline Messaging (locked)

- One-line pitch: "It finds AI failures before customers do, shows why they happened, and proves the fix worked." (from 30_SECOND_PITCH.md)
- Differentiation line: "Observability records what happened. ProofLoop verifies reality." (from OBJECTION_HANDLING.md)
- Closing line: "ProofLoop catches AI failures before your customers do."
- Flagship number: 386 → 16, 95.8% improvement.

These are locked. Changes below must not contradict them.

## Fix Log

| ID | Date | Triggering confusion | Change made | File(s) affected | Retest result |
|---|---|---|---|---|---|
| | | | | | |

## Candidate Fixes (pre-planned, apply as needed)

### F-1 — Lead with the customer complaint

- If CF-3 occurs: open the demo on the customer email ("I was told refunds are
  only available for 14 days, but your policy says 30."), not the dashboard.
- Expected effect: problem clarity rises; "not sure what problem" drops.

### F-2 — Repeat "Verifies reality"

- If CF-2 occurs: state "ProofLoop verifies reality, not traces" twice — once
  at the hook and once at the evidence view.
- Expected effect: LangSmith Test pass rate rises.

### F-3 — Drop architecture from the 30-second exposure

- If CF-1 occurs: remove any mention of Stripe/Git/policy connectors, engines,
  or pipelines from the 30-second exposure. Show only complaint, claim, reality,
  diff, before/after.
- Expected effect: "too much architecture" drops to zero.

### F-4 — Anchor on 386

- If "don't understand 386" occurs: say "386 customers affected" aloud once and
  pause. Do not read the rest of the UI.
- Expected effect: Q4 pass rate rises.

### F-5 — Slow the evidence view

- If "don't understand Policy Drift" occurs: hold the evidence view for the full
  10 seconds; do not advance early. Let the diff land.
- Expected effect: Q3 pass rate rises.

## Rules

- Change one thing at a time. Do not bundle fixes.
- Re-run the full 10-person cohort (or a fresh 5-person cohort) after each fix.
- Log the before/after pass rate for the confusion the fix targeted.
- If a fix does not move the metric, revert it and try the next candidate.
- Never weaken the locked baseline messaging to chase a metric.