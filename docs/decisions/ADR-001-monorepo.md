# ADR-001 — Monorepo

**Status:** Accepted
**Date:** 2026-12-01

## Context

ProofLoop has a frontend, backend, shared contracts, and a demo dataset. Splitting
these into separate repositories adds version skew and deployment friction during a
short hackathon.

## Decision

Use a single monorepo:

```
backend/  frontend/  shared/  demo/  docs/  tests/  scripts/  docker/
```

## Consequences

- One clone, one CI pipeline, atomic changes across contracts.
- Shared TypeScript contracts live in `shared/`; Python contracts in `backend/schemas/`.
- The two contract sources must be kept in sync manually (acceptable at this size).
