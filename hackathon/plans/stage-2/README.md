# Stage 2 — Sprint Planning (Index)

**Project:** ProofLoop — Reality Verification Layer for AI Systems (codename SilentFail)
**Status:** Defined (frozen). No code yet.

Stage 2 answers one question: **How do we guarantee ProofLoop gets built successfully in a hackathon timeframe?**

Stage 1 designed the **system**. Stage 2 designs the **execution**.

## Philosophy

Build **a believable version of the Reality Verification Layer that demonstrates the future** — not a complete architecture. Every task must move the 7-step demo loop forward.

## Deliverables (split by file — do not merge)

| # | Deliverable | File | Covers |
|---|---|---|---|
| 2.1 | Sprint Plan | [`SPRINT_PLAN.md`](./SPRINT_PLAN.md) | MVP success (7 steps), M0–M6 milestones, timeline (canonical + compressed for Dec 4), daily plan, scope lock, demo success, DoD |
| 2.2 | Dependency Graph | [`DEPENDENCY_GRAPH.md`](./DEPENDENCY_GRAPH.md) | core tree, node dependencies, critical paths A/B/C, execution order, parallelization, blocking matrix, cut strategy |
| 2.3 | Build Order | [`BUILD_ORDER.md`](./BUILD_ORDER.md) | correct vs wrong order, frozen 9-step sequence, timeboxes, shippable slices, cut order |
| 2.4 | Risk Register | [`RISK_REGISTER.md`](./RISK_REGISTER.md) | R1–R6 with severity/likelihood/score, impact, mitigation, contingency, triggers, owners, review cadence |
| 2.5 | Acceptance Criteria | [`ACCEPTANCE_CRITERIA.md`](./ACCEPTANCE_CRITERIA.md) | global MVP loop, per-milestone criteria, demo acceptance, judge 15s test, non-functional + scope criteria |

## Frozen Execution Order

```
M0 Dataset → M1 Claims → M3 Policy → M2 Stripe → M4 Git → M5 Failure+UI → M6 Demo
```

(Milestone IDs are labels; execution order follows demo value. Policy before Stripe.)

## Scope Lock

**In:** Stripe, Git, Policy connectors; 6-type taxonomy; 3 demo failures; fix preview; reverification; 5 screens; one-command demo.
**Out:** Slack, Email providers, Jira, Grafana, DB checks, webhooks, auto-fix, auth, multi-tenancy, billing, analytics, tracing explorer, eval platform, agent framework.

## Stage 2 Exit Criteria

- [x] Milestones defined
- [x] Acceptance criteria defined
- [x] Dependency graph complete
- [x] Critical path identified
- [x] Risk register approved
- [x] MVP cut strategy defined
- [x] Build order frozen
- [x] Scope lock frozen
- [x] Demo success criteria frozen

Once frozen → **Stage 3 — Core Engine Development**.
