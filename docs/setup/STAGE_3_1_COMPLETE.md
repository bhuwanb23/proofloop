# Stage 3.1 — Project Setup (Complete)

**Date:** 2026-12-01
**Outcome:** 0 product features, 100% development readiness.

## Delivered

| Area | Status | Location |
|---|---|---|
| Monorepo layout | ✅ | `backend/ frontend/ shared/ demo/ docs/ scripts/ tests/ docker/ .github/` |
| Backend skeleton (bootable) | ✅ | `backend/main.py`, `backend/api/`, `backend/core/`, `backend/connectors/`, `backend/models/`, `backend/schemas/`, `backend/storage/`, `backend/config/` |
| Frontend skeleton (bootable) | ✅ | `frontend/` (Next.js app router shell + health badge) |
| Shared contracts | ✅ | `shared/types`, `shared/enums`, `shared/constants`, `shared/contracts` |
| Demo dataset (frozen) | ✅ | `demo/traces`, `demo/artifacts`, `demo/policies`, `demo/expected`, `demo/scenarios`, `demo/repo-fixture` |
| Testing foundation | ✅ | `tests/unit`, `tests/integration`, `tests/verification`, `tests/scenarios` |
| CI pipeline | ✅ | `.github/workflows/ci.yml` (lint + test + build) |
| Coding standards | ✅ | Ruff (`pyproject.toml`), ESLint, Prettier, TypeScript strict |
| Architecture decisions | ✅ | `docs/decisions/ADR-001..003` |
| Docker | ✅ | `docker/Dockerfile.backend`, `docker/Dockerfile.frontend`, `docker-compose.yml` |
| Makefile | ✅ | `Makefile` |

## Verification evidence

| Check | Command | Result |
|---|---|---|
| Backend imports/boots | `uvicorn backend.main:app` | ✅ startup complete |
| Health endpoint | `GET /api/v1/health` | ✅ `200 {"status":"ok","db":"ok"}` |
| Lint | `python -m ruff check backend tests` | ✅ All checks passed |
| Tests | `python -m pytest` | ✅ 26 passed |
| Demo dataset | `python scripts/validate_demo.py` | ✅ 3 scenarios, 4 claim failures, 3 failure modes |
| Frontend build | `npm run build` | ✅ compiled + typecheck + 4 static pages |

## Frozen decisions

- Monorepo (ADR-001)
- FastAPI + Pydantic v2 (ADR-002)
- Rule-first verification; LLM never decides pass/fail (ADR-003)
- SQLite storage (`proofloop.db`, gitignored)
- Three connectors only: Stripe, Git, Policy
- 6-type failure taxonomy

## Next

Stage 3.2 — Claim Extraction Engine: raw trace → structured claims.
