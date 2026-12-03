# Hostile QA

Difficult scenarios and how to handle them without losing the room.

## "This is like LangSmith."

Critical problem. Answer: LangSmith records what the AI said. ProofLoop
verifies whether reality agreed. Traces are the input; verification against
Stripe, Git, and policy artifacts is the output. Do not let the comparison
stand.

## "Interesting architecture."

Bad signal — they are not hearing the value. Stop talking about connectors.
Return to the customer email and the 386 → 16 number.

## "Interesting observability platform."

Very bad signal. Say: "Observability tells you the agent ran. ProofLoop tells
you the agent was wrong, and proves the fix worked." Then show Before/After.

## "The UI failed."

Switch to screenshots, then the 150-second video, then the PDF. The frozen
numbers do not change. Never debug in front of judges.

## "Can this be wrong?"

Yes, if the underlying artifact is wrong. The verification is deterministic
against the artifact, not against another model's opinion. That is the point:
reality is the source of truth, not the AI.

## "Are the findings hallucinated?"

No. ProofLoop does not ask an LLM to decide pass or fail. It compares claims
against Stripe, Git, and policy artifacts.

## "Who buys this, really?"

AI teams shipping customer-facing agents. The moment an agent touches money,
code, or policy, a wrong answer reaches a customer. That is the buyer.

## "Why not just use tests?"

Tests check code before shipping. ProofLoop checks what the AI actually did in
production, against reality, and proves the fix worked after.

## "Show me it running on a real agent."

The MVP uses frozen traces from a real support-agent flow. The architecture is
connector-based, so Stripe, Git, and policy are the first three connectors, not
the last.

## Recovery rule

If a hostile question derails the room, answer in one sentence, then return to
the script. Do not chase the question.
