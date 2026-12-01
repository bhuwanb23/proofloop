# Define Sprint 1 — Reality Verification Layer for AI Systems

**Hackathon:** Hack4TodayOrg LaunchPad Hacks, deadline Dec 4, 2026.
**Phase:** Define Sprint 1 (pre-PRD). No building yet.

---

## D1. Product Thesis (one paragraph)

AI systems increasingly take autonomous actions and report success, but the gap between what the AI claims and what actually happened is invisible until a customer, a bill, or a breach surfaces it. We are building the **Reality Verification Layer**: a system that treats every AI assertion as a claim to be verified against real-world artifacts (Stripe receipts, policy versions, DB rows, email-delivery logs) and surfaces the gap — with evidence, severity, and a proposed fix — before humans or customers discover it. Unlike observability tools that record what the AI said it did, we verify what actually happened, turning silent failures into loud, fixable, ranked failure modes.

## D2. Category Definition

- **Category that exists today:** "Agent Observability / LLM Tracing / Evals" — LangSmith, Langfuse, Braintrust, Arize Phoenix, AgentOps, three.dev. These record traces, prompts, costs, and run evals you write by hand.
- **Category we are creating:** "Reality Verification Layer for AI Systems" / "Trust Infrastructure for Autonomous Agents" / "Assertion-to-Reality Verification."
- **The shift:** from "what did the AI say/do" (trace) to "did reality match the claim" (verification against external artifacts). Observability = black-box recording. Reality verification = claim-vs-artifact diffing + fix loop.

## D3. 10-second Differentiation

**Q: "Why can't LangSmith do this?"**
**A:** "LangSmith records what your agent said it did. We verify what actually happened against the real artifact — a Stripe charge, a policy version, a DB row — and hand the fix to your coding agent. No handcrafted evals, no proxy required."

**Stronger wedge (Artifact verification):** Don't trust agent output. Verify reality. Agent says "I updated Stripe" → SilentFail shows the Stripe artifact. Most observability stops at **Detect**; we do **Detect → Understand → Fix → Verify**.

## D4. Reality Verification Model (core data model)

| Field | Definition | Example |
|---|---|---|
| **Claim** | What the agent asserted | "Refund of $50 issued to customer #1234" |
| **Evidence** | Agent's own output/log/trace supporting the claim | Trace line + tool result |
| **Reality** | External artifact/state | Stripe refund object, policy v4, DB row, email delivery status |
| **Gap** | Mismatch between claim and reality | none / value mismatch / missing artifact / stale reference |
| **Impact** | Severity × blast radius | customer damage, money damage, compliance damage, trust damage, reputation damage |
| **Fix** | Proposed change + confidence + before/after | `policy_loader.py` line 84; confidence 97% |

## D5. Magical Demo Script (second-by-second)

- **0–20s Problem:** "Your agent said it refunded the customer. Did it?" Show agent chat: "Refund of $50 approved for order #4821." Then a customer complaint email arrives: "I never got my refund."
- **20–50s Failure:** SilentFail ingests the agent trace + the Stripe artifact. Detects mismatch: claim "refund issued" vs reality "no refund object in Stripe for order #4821."
- **50–90s Detection:** Dashboard shows failure mode "Wrong/missing refund" — 386 of 8,124 conversations. Root cause: "Policy v4 not loaded; agent used stale v3 refund window." Evidence panel: trace line + Stripe API response + policy doc diff.
- **90–120s Fix:** "Suggested Fix: `policy_loader.py` line 84 — load latest policy before refund decision." Confidence 97%. One click → coding agent (Claude Code) applies fix.
- **120–150s Verification:** Re-run on next 8,029 conversations → 386 → 16. Before/after chart. "Silent failures prevented before customers discovered them."

## D6. MVP Kill List (explicitly reject)

- Observability dashboard / tracing explorer / analytics suite → smells like Langfuse; reject.
- Eval platform / handcrafted dataset authoring → we auto-discover from traffic; reject.
- Agent framework / orchestration → we verify, don't orchestrate; reject.
- Generic LLM proxy with no verification → commodity; reject.
- Multi-tenant SaaS billing/admin → out of scope for hackathon; reject.
- Broad 440-check launch audit → that's LaunchGuard's lane; reject for SilentFail.
- Chat UI for chatting with traces → not the value; reject.

## Reality Distortion Map (Stage 2)

- **Level 1 — AI Claims:** Refund granted, Order shipped, Payment collected, File modified, Issue fixed, User notified, Email sent, Record updated.
- **Level 2 — Reality:** Refund failed/missing, Order never moved, Webhook broken, Wrong file changed, Bug still exists, Email never sent, Record stale.
- **Level 3 — Impact:** Customer damage, Money damage, Compliance damage, Trust damage, Reputation damage, Data damage.

This map is the taxonomy behind the Claim/Reality/Gap fields in D4.

## The One Metric (Stage 3)

- **Weak:** "failure modes found."
- **Strong:** "silent failures prevented before customers discovered them."
- **Primary metric:** Silent failures prevented before customer discovery (count + % of total agent actions).
- **Secondary:** time-to-detect (minutes vs days), failure-rate drop after fix (386 → 16), % of agent claims verified against real artifacts.

## Eliminate Ideas (Stage 5)

| Idea | Pain | Build Risk | Demo Quality | Judge Fit |
|---|---|---|---|---|
| SilentFail | 10 | 8 | 10 | 10 |
| LaunchGuard | 9 | 4 | 8 | 8 |
| CostLens | 8 | 5 | 7 | 8 |

SilentFail has the highest upside but risk of becoming "another observability dashboard" — mitigated by the D6 kill list + artifact-verification wedge + magical demo. LaunchGuard remains the low-risk fallback.

## Probability Split (post Define Sprint 1)

**SilentFail 60% | LaunchGuard 30% | CostLens 10%**

## Next

If Define Sprint 1 survives scrutiny → Define Final → PRD → MVP Scope Lock → System Design → Build. Do not build yet.
