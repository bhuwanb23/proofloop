# API

Base: `http://localhost:8000/api/v1`

| Method | Path | Stage |
|---|---|---|
| GET | `/health` | 3.1 (live) |
| POST | `/claims/extract` | 3.2 (live) |
| POST | `/runs` | 3.2 |
| GET | `/runs` | 3.2 |
| GET | `/runs/{run_id}` | 3.2 |
| POST | `/verify` | 3.7 |
| GET | `/failures` | 3.7 |
| GET | `/failures/{failure_id}` | 3.7 |
| GET | `/suggestions/{failure_id}` | 3.7 |
| POST | `/runs/{run_id}/reverify` | 3.7 |

As of Stage 3.2, `/claims/extract` is live. It accepts either a `run_id` or an
inline `trace`; inline traces are supported until run persistence lands. All
other non-health endpoints return `501 NOT_IMPLEMENTED` with the canonical error
envelope.

Full spec: [`hackathon/plans/stage-1/API_SPEC.md`](../../hackathon/plans/stage-1/API_SPEC.md).
Code: `backend/api/`.
