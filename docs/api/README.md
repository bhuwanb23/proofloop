# API

Base: `http://localhost:8000/api/v1`

| Method | Path | Stage |
|---|---|---|
| GET | `/health` | 3.1 (live) |
| POST | `/runs` | 3.2 |
| GET | `/runs` | 3.2 |
| GET | `/runs/{run_id}` | 3.2 |
| POST | `/claims/extract` | 3.2 |
| POST | `/verify` | 3.7 |
| GET | `/failures` | 3.7 |
| GET | `/failures/{failure_id}` | 3.7 |
| GET | `/suggestions/{failure_id}` | 3.7 |
| POST | `/runs/{run_id}/reverify` | 3.7 |

In Stage 3.1 every non-health endpoint returns `501 NOT_IMPLEMENTED` with the
canonical error envelope.

Full spec: [`hackathon/plans/stage-1/API_SPEC.md`](../../hackathon/plans/stage-1/API_SPEC.md).
Code: `backend/api/`.
