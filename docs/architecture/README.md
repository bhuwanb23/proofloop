# Architecture

ProofLoop is a **Reality Verification Engine**:

```
Claim -> Artifact -> Verification -> Failure -> Fix -> Reverification
```

It is a modular monolith: one FastAPI backend, one Next.js frontend, SQLite storage,
and three artifact connectors (Stripe, Git, Policy). The verification core is
deterministic; the LLM only summarizes and suggests.

Connector framework: [`CONNECTOR_FRAMEWORK.md`](./CONNECTOR_FRAMEWORK.md).
Stripe connector: [`STRIPE_CONNECTOR_SPEC.md`](./STRIPE_CONNECTOR_SPEC.md).
Policy connector: [`POLICY_CONNECTOR_SPEC.md`](./POLICY_CONNECTOR_SPEC.md).
Git connector: [`GIT_CONNECTOR_SPEC.md`](./GIT_CONNECTOR_SPEC.md).

Full spec: [`hackathon/plans/stage-1/SYSTEM_ARCHITECTURE.md`](../../hackathon/plans/stage-1/SYSTEM_ARCHITECTURE.md).

## Component map (code)

| Component | Location |
|---|---|
| API layer | `backend/api/` |
| Verification core | `backend/core/` |
| Connectors | `backend/connectors/` |
| Domain entities | `backend/models/` |
| Wire contracts | `backend/schemas/`, `shared/` |
| Storage | `backend/storage/` |
| Frontend | `frontend/` |
| Demo dataset | `demo/` |
