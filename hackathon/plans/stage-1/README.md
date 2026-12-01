# Stage 1 — Product Design (Index)

**Project:** ProofLoop — Reality Verification Layer for AI Systems (codename SilentFail)
**Status:** Defined (frozen for build). No code yet.

Stage 1 is split into four detailed, self-contained deliverables. Each is a separate file; do not merge them.

| # | Deliverable | File | Covers |
|---|---|---|---|
| 1.1 | System Architecture | [`SYSTEM_ARCHITECTURE.md`](./SYSTEM_ARCHITECTURE.md) | 11 components, service boundaries, data flow, tech stack, repo structure, deployment, build order, NFRs, security, testing, scope |
| 1.2 | Domain Model | [`DOMAIN_MODEL.md`](./DOMAIN_MODEL.md) | 6 entities, typed fields, enums, relationships, ERD, SQLite DDL, JSON schemas, invariants, sample records |
| 1.3 | API Spec | [`API_SPEC.md`](./API_SPEC.md) | 10 endpoints, request/response schemas, examples, error model, idempotency, sequence |
| 1.4 | UX Spec | [`UX_SPEC.md`](./UX_SPEC.md) | user flow, 5 screens with wireframes, components, states, copy, accessibility, demo path |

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

Once frozen, proceed to **Stage 2 — Sprint Planning**, then **Stage 3 — Core Engine Development**.

## Key decisions carried from prior phases

- Backend: Python + FastAPI; Frontend: Next.js + React + Tailwind + shadcn/ui; Storage: SQLite.
- Deterministic verification core; LLM only summarizes/suggests, never decides pass/fail.
- Exactly 3 connectors (Stripe, Git, Policy). Email/webhook/DB = Stage 10 stretch.
- Demo Failure C (notification) is Git-verifiable via a committed `outbox/sent-log.json`, keeping the 3-connector cap.
