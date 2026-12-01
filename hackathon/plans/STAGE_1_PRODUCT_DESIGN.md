# Stage 1 — Product Design (Overview / Index)

**Project:** ProofLoop — Reality Verification Layer for AI Systems (codename SilentFail)
**Parent plan:** `hackathon/plans/PROOFLOOP_MASTER_PLAN_V1.md`
**Status:** Defined. Not built. No coding yet.

> This is the most important engineering stage of the entire project. Most teams spend 2 days ideating and 12 days coding; the best spend 4 days designing and 8 days coding — because architecture errors are exponentially more expensive than implementation errors.

At the end of Stage 1, a new engineer should understand: what exists, why it exists, how components communicate, what data flows, what is in/out of scope, what to build first, and how success is measured.

## Architecture Philosophy

ProofLoop is **not** an observability platform, tracing platform, agent runtime, LLM gateway, or monitoring dashboard. It **is** a **Reality Verification Engine**.

```
Claim → Artifact → Verification → Failure → Fix → Reverification
```

If a component does not help this loop, it must not exist.

## Detailed Deliverables (split by file — do not merge)

| # | Deliverable | File |
|---|---|---|
| 1.1 | System Architecture | [`stage-1/SYSTEM_ARCHITECTURE.md`](./stage-1/SYSTEM_ARCHITECTURE.md) |
| 1.2 | Domain Model | [`stage-1/DOMAIN_MODEL.md`](./stage-1/DOMAIN_MODEL.md) |
| 1.3 | API Spec | [`stage-1/API_SPEC.md`](./stage-1/API_SPEC.md) |
| 1.4 | UX Spec | [`stage-1/UX_SPEC.md`](./stage-1/UX_SPEC.md) |
| — | Stage 1 index | [`stage-1/README.md`](./stage-1/README.md) |

## Stage 1 Exit Criteria

- [x] Architecture defined
- [x] Domain entities defined
- [x] Data flow defined
- [x] APIs defined
- [x] Screens defined
- [x] Verification sources locked (Stripe, Git, Policy)
- [x] Failure taxonomy locked (6 types)
- [x] MVP scope locked
- [x] Demo flow locked

Once frozen → **Stage 2 — Sprint Planning** → **Stage 3 — Core Engine Development**.
