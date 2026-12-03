# Objection Handling

Pre-answered questions. Each answer must be deliverable in under 10 seconds.

## Q1 — Why not LangSmith?

LangSmith records traces. ProofLoop verifies whether the AI's claim was actually
true against reality.

## Q2 — How is this different from monitoring?

Monitoring tells you something failed. ProofLoop tells you whether the AI's
claim was actually true.

## Q3 — Can this work with real agents?

Yes. The MVP uses Stripe, Git, and policy systems, but the architecture is
connector-based.

## Q4 — Why is this important?

Because customers currently discover AI failures before developers do.

## Q5 — What's the killer feature?

Reverification. ProofLoop doesn't just find a problem; it proves the fix worked.

## Q6 — Are these findings hallucinated?

No. ProofLoop doesn't trust AI output. It verifies against Stripe, Git, and
policy artifacts.

## Q7 — Can ProofLoop be wrong?

It can be wrong only if the underlying artifact is wrong. The verification is
deterministic against the artifact, not against another model's opinion.

## Q8 — Why trust it?

It never asks an LLM to decide pass or fail. Reality is the source of truth.

## Q9 — Who buys this?

AI teams deploying customer-facing agents, where a wrong answer reaches a
customer.

## Q10 — Why now?

Because agents are moving from demos to production, and customers are the first
to notice when they're wrong.

## Q11 — What's the market?

Any team shipping AI that makes claims about money, code, policy, or
communication. The MVP proves the pattern on three connectors.

## Category differentiation

Observability records what AI said. ProofLoop verifies whether reality agrees.
That is the line. Do not blur it.
