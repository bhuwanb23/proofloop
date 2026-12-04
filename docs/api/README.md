# API

Base: `http://localhost:8000/api/v1`

The API supports both persisted runs and direct inline traces. Run-based requests
store the uploaded trace in SQLite, so a client can create a run once and then
extract claims or verify it by `run_id`.

| Method | Path | Status |
|---|---|---|
| GET | `/health` | Live |
| GET | `/demo/status` | Live |
| POST | `/runs` | Live |
| GET | `/runs` | Live |
| GET | `/runs/{run_id}` | Live |
| POST | `/runs/{run_id}/reverify` | Live (`current`/demo `fixed`) |
| POST | `/claims/extract` | Live |
| POST | `/verify` | Live |
| POST | `/reverification/compare` | Live |
| POST | `/failures/classify` | Live |
| POST | `/failures/prioritize` | Live |
| POST | `/failures/cluster` | Live |
| POST | `/failures/explorer` | Live |
| POST | `/failures/evidence` | Live |
| POST | `/failures/root-cause` | Live |
| POST | `/failures/fix-recommendation` | Live |
| GET | `/failures` | Planned |
| GET | `/failures/{failure_id}` | Planned |
| GET | `/suggestions/{failure_id}` | Planned |

Unsupported endpoints return `501 NOT_IMPLEMENTED` with the canonical error
envelope. The full frozen contract is in
[`hackathon/plans/stage-1/API_SPEC.md`](../../hackathon/plans/stage-1/API_SPEC.md).
Implementation lives under `backend/api/`.
