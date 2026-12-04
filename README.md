# ProofLoop

**Reality Verification Layer for AI Systems** — codename SilentFail.

> Observability records what the AI said. Reality Verification checks whether reality agrees.

ProofLoop extracts claims from AI agent traces, fetches the real artifacts (Stripe, Git, policy docs), and reports where the agent's claim and reality disagree — with evidence, severity, a suggested fix, and a before/after re-verification.

**Hackathon:** Hack4TodayOrg LaunchPad Hacks — deadline Dec 4, 2026.

---

## Quickstart

```bash
# 1. Install backend deps
pip install -r backend/requirements.txt

# 2. Install frontend deps
cd frontend && npm install && cd ..

# 3. Run backend
uvicorn backend.main:app --reload --port 8000

# 4. Run frontend (new terminal)
cd frontend && npm run dev
```

Open http://localhost:3000. API docs at http://localhost:8000/docs.

With Docker (if installed):

```bash
docker compose up
```

---

## Monorepo layout

```
.
├── backend/        # FastAPI — verification core, connectors, API
├── frontend/       # Next.js — judge-facing UI (5 screens)
├── shared/         # TypeScript contracts shared by FE/BE
├── demo/           # Demo dataset: traces, artifacts, policies, expected, scenarios
├── docs/           # Architecture, domain, API, setup, roadmap, ADRs
├── scripts/        # Dev/seed helpers
├── tests/          # unit / integration / verification / scenarios
├── docker/         # Dockerfiles
├── .github/        # CI workflow
├── hackathon/      # Planning archive (Empathize → Define → Ideate → Master Plan → Stage 1–2)
├── .env.example
├── docker-compose.yml
├── Makefile
└── README.md
```

---

## Stage status

| Stage | Status |
|---|---|
| 0 — Discovery & Definition | ✅ Complete |
| 1 — Product Design | ✅ Defined |
| 2 — Sprint Planning | ✅ Defined |
| 3.1 — Project Setup | ✅ Complete |
| 3.2 — Claim Extraction | ✅ Complete |
| 3.3 — Connector Framework | ✅ Complete |
| 3.4 — Stripe Connector | ✅ Complete |
| 3.5 — Policy Connector | ✅ Complete |
| 3.6 — Git Connector | ✅ Complete |
| 3.7 — Verification Engine | ✅ Complete |
| 4 — Failure Intelligence | ✅ Complete |
| 5 — Fix Intelligence | ✅ Complete |
| 6 — Frontend | ✅ Complete |
| 7 — Demo System | ✅ Complete |
| 8 — Validation | ✅ Complete |
| 9 — Devpost Submission | ✅ Complete |

Planning docs live in [`hackathon/`](./hackathon) and [`hackathon/plans/`](./hackathon/plans).

---

## What Stage 3.1 delivers

0 product features, 100% development readiness:

- repository + folder structure
- bootable backend and frontend
- shared contracts
- frozen demo scenarios
- testing foundation + CI
- coding standards
- architecture decision records

See [`docs/setup/README.md`](./docs/setup/README.md).

---

## Environment

Copy `.env.example` to `.env` and fill in:

| Variable | Purpose |
|---|---|
| `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` | LLM (optional in 3.1) |
| `STRIPE_API_KEY` | Stripe test mode |
| `DATABASE_URL` | `sqlite:///./proofloop.db` |
| `GIT_REPO_PATH` | Real repository to verify (empty = demo fixture) |
| `POLICY_PATH` | Policy docs directory |

---

## License

MIT — see [`LICENSE`](./LICENSE).

## Current API limitations

Persisted runs, run-based claim extraction, verification, and demo reverification
are implemented. The dashboard uses the live analysis endpoints directly.
`GET /api/v1/failures`, `GET /api/v1/failures/{failure_id}`, and
`GET /api/v1/suggestions/{failure_id}` remain planned and intentionally return
the canonical `501 NOT_IMPLEMENTED` response; use the POST failure-intelligence
endpoints listed in [`docs/api/README.md`](./docs/api/README.md) for the current
workflow.
