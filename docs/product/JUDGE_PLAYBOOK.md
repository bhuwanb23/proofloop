# Judge Playbook

ProofLoop is a competition-ready performance, not a product walkthrough. Judges
need pain, solution, and outcome — not connectors, engines, or architecture.

## Judge personas

### Judge A — Builder (staff engineers, architects, maintainers)

Question: *Can this actually work?*

Wins them: claim → artifact → verification, deterministic evidence, reverification.

### Judge B — Startup (founders, VCs, mentors)

Question: *Who pays for this?*

Wins them: 386 customers affected, 370 failures prevented, "ProofLoop finds
failures before customers."

### Judge C — Product (PMs, directors, innovation leads)

Question: *Does this solve a real problem?*

Wins them: customer complaint, Policy Drift, business impact.

### Judge D — Non-technical

Question: *Can I understand this?*

Wins them: 386 ↓ 16, 95.8% improvement.

## Simulation rounds

### Round 1 — Cold demo

Listener knows nothing. Measure: can they explain ProofLoop back within 30
seconds? Target: 80% success.

### Round 2 — Technical scrutiny

Attacks assumptions. Expected answers under 10 seconds (see
[OBJECTION_HANDLING.md](./OBJECTION_HANDLING.md)).

### Round 3 — Startup challenge

Who buys, why now, market size. Answer: AI teams deploying customer-facing
agents; because customers currently discover failures first.

### Round 4 — Skeptic challenge

Are findings hallucinated? Can ProofLoop be wrong? Why trust it? Answer: ProofLoop
does not trust AI output; it verifies against Stripe, Git, and policy artifacts.

## Rehearsal schedule

1. Finish in 5 minutes.
2. Finish in 3 minutes.
3. Hit 150 seconds exactly.
4. No script.
5. Hostile judge simulation.

Minimum 10 full demo runs before submission.

## Demo scorecard

After every rehearsal, score 0–10 on Clarity, Speed, Impact, Memorability, and
Confidence. Target 45+/50 before final submission (see
[DEMO_SCORECARD.md](./DEMO_SCORECARD.md)).

## Memorability test

After the demo, ask: *What does ProofLoop do?*

Desired answer: *It finds AI failures before customers do, shows why they
happened, and proves the fix worked.*

If they cannot say that, the demo failed.

## Weak signals

Fix immediately if the audience says:

- "Interesting architecture." — bad.
- "Interesting observability platform." — very bad.
- "This is like LangSmith." — critical problem.

Desired reaction: *Oh. You're verifying reality, not just traces.*

## Body language

Do: pause after "386 customers affected", after "95.8% improvement", and after
the closing line.

Don't: rush, narrate every click, or read the UI aloud.

## Backup scenario

Assume the UI fails. You must still explain from screenshots alone, then from
the recorded video alone. If yes, competition-safe.

## Final judge narrative

> AI says: refund approved.
> Reality says: wrong policy used.
> ProofLoop detected 386 affected customers, identified the root cause,
> recommended a fix, and verified a 95.8% improvement.
> That's why customers never discovered the issue first.
