# Narrative Lock — Stage 9.1 (Hackathon Narrative / Submission Story)

## Status

**FROZEN.** This narrative is the single submission story. It must be reused
consistently across the README, demo video, presentation, Devpost submission,
landing page, and Q&A. Consistency wins hackathons.

## The Golden Narrative Structure

Never use: Feature → Feature → Feature.

Use:

```
Problem
   ↓
Failure
   ↓
ProofLoop
   ↓
Result
```

This is the narrative humans naturally understand.

---

## Part 1: Problem

Start with pain. Not technology, not AI, not architecture.

### Script

Today's AI systems are being trusted with customer support, payments, compliance
checks, and operational decisions.

Companies invest heavily in monitoring, tracing, and observability platforms, yet
one critical problem remains:

AI systems can confidently claim they completed an action even when reality says
otherwise.

Most organizations discover these failures only after a customer complains.

By then, trust is already lost.

### Visual

```
AI Agent
   ↓
"Refund completed"

Everything appears healthy
   ↓

Customer Email
   "Your refund never arrived."
```

---

## Part 2: Failure

Make the pain real using the flagship scenario.

### Script

Imagine a customer support agent handling thousands of refund requests.

The system reports:

Success Rate = 97%

Everything looks healthy.

But the agent is still using:

Policy v3

while the business has already moved to:

Policy v4.

As a result:

386 customers

receive incorrect decisions.

Nothing crashed.

No alert fired.

The customer discovered the problem first.

### Key Line

> **AI didn't fail because it crashed. It failed because it was confidently wrong.**

This is the most memorable sentence in the entire submission.

---

## Part 3: ProofLoop

Introduce the product.

### Script

ProofLoop is a Reality Verification Layer for AI systems.

Instead of trusting what an AI claims happened, ProofLoop verifies those claims
against reality.

For every AI action, ProofLoop performs:

```
Claim
   ↓
Artifact Verification
   ↓
Failure Detection
   ↓
Root Cause Analysis
   ↓
Fix Recommendation
   ↓
Reverification
```

Examples:

```
Refund Claim
   ↓
Verify Against Stripe

Policy Decision
   ↓
Verify Against Active Policy

Code Change
   ↓
Verify Against Git
```

ProofLoop doesn't ask:

> "What did the AI say?"

ProofLoop asks:

> "Did reality agree?"

### One-Line Positioning

> **ProofLoop catches AI failures before customers do.**

Use this repeatedly.

---

## Part 4: Result

Show transformation. Outcome, not technology.

### Script

In our demo, ProofLoop detected a critical Policy Drift failure affecting:

386 customers

It automatically:

- ✅ Verified reality
- ✅ Identified the root cause
- ✅ Recommended the fix
- ✅ Re-ran verification

After the fix:

```
386
 ↓
16
```

Result:

95.8% improvement

and

370 customer-facing failures prevented.

### Final Closing Statement

> AI systems don't fail when they crash. They fail when they confidently tell
> you something happened that never did.
>
> ProofLoop ensures reality gets the final vote.

Pause. End.

---

## 30-Second Version

For judges walking past your booth:

AI systems often claim actions succeeded even when reality disagrees. Companies
usually discover these failures only after customers complain. ProofLoop
verifies AI claims against real-world artifacts like policies, transactions,
and code changes, identifies root causes, recommends fixes, and proves those
fixes worked. In our demo, we reduced a critical failure affecting 386
customers down to 16, preventing 370 customer-facing failures before customers
discovered them.

---

## Devpost Narrative Structure

### Problem

AI failures are often invisible until customers discover them.

### Why Existing Solutions Fall Short

Observability platforms show what AI said.

They don't verify whether it was true.

### Solution

ProofLoop verifies AI claims against reality.

### How It Works

```
Claim
   ↓
Verify
   ↓
Classify
   ↓
Explain
   ↓
Fix
   ↓
Reverify
```

### Impact

```
386
 ↓
16

95.8% Improvement
```

### Vision

Make reality verification a standard layer in every AI system.

---

## Narrative Lock (Exit Artifact)

```
PROBLEM
Customers discover AI failures first.

   ↓

FAILURE
Policy Drift affected 386 customers.

   ↓

PROOFLOOP
Verifies AI claims against reality.

   ↓

RESULT
386 → 16
95.8% Improvement
370 failures prevented.
```

## Locked Numbers

- Refund Missing: 87 → 2 / 97.7%
- Policy Drift: 386 → 16 / 95.8% / 370 prevented
- Email Mismatch: 52 → 5 / 90.4%
- Total prevented: 519

## Locked Lines

- "AI didn't fail because it crashed. It failed because it was confidently wrong."
- "ProofLoop catches AI failures before customers do."
- "ProofLoop ensures reality gets the final vote."
- "Observability records what the AI said. Reality Verification checks whether reality agrees."

## Usage

This narrative must now remain frozen and be reused consistently across the
README, demo video, presentation, Devpost submission, landing page, and Q&A.
