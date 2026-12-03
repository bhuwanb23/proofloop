# Docker Setup (Stage 7.3)

One command starts the demo. Build once before the event, then only start
containers in front of judges.

## Build once (before the event)

```bash
docker compose build
```

This builds two images:

| Image | Dockerfile | Contents |
|---|---|---|
| `proofloop-backend:demo` | `docker/Dockerfile.backend` | FastAPI, `backend/`, frozen `demo/` dataset |
| `proofloop-frontend:demo` | `docker/Dockerfile.frontend` | Next.js production build, static demo traces |

The frontend image uses `npm ci` against the committed lockfile and inlines
`NEXT_PUBLIC_API_BASE_URL` at build time. The backend image installs only
`backend/requirements.txt` and copies the API plus the demo dataset.

## Launch (during the demo)

```bash
docker compose up
```

That is the whole demo environment. Then open
[http://localhost:3000](http://localhost:3000).

## What compose guarantees

- **Healthchecks** on both containers (Python `urllib` for the API, Node `fetch`
  for the UI).
- **Ordering**: the frontend starts only after the backend is healthy
  (`condition: service_healthy`).
- **No external keys**: `STRIPE_API_KEY`, `OPENAI_API_KEY` and
  `ANTHROPIC_API_KEY` are deliberately absent, so every connector stays on its
  fixture source.
- **SQLite only**: `DATABASE_URL=sqlite:////data/proofloop.db`, stored in the
  named `proofloop-data` volume.
- **Restart on failure** with `restart: unless-stopped`.

## Ports and endpoints

| URL | Purpose |
|---|---|
| `http://localhost:3000` | Demo UI (all five screens plus `/open/*`) |
| `http://localhost:8000/health` | Service health |
| `http://localhost:8000/api/v1/demo/status` | Dataset readiness |

Both `localhost` and `127.0.0.1` are allowed CORS origins, so a judge opening
either hostname never sees a browser fetch error.

## Startup budget

`docker compose up` after the images exist should reach a healthy dashboard in
under 30 seconds. Healthchecks run every 3 seconds with a 5-second start period,
so the environment reports ready as soon as both probes pass.

## Offline notes

- Demo traces are baked into the frontend image; no fetch to a CDN or API.
- The image build needs network once (npm and pip); the demo run does not.
- `python scripts/check_offline.py` scans the runtime path for external hosts.

## Troubleshooting

| Symptom | Check |
|---|---|
| Dashboard shows "Failed to fetch" | `curl http://localhost:8000/health`; the API container may still be starting |
| Port 3000 or 8000 busy | stop the local dev server, then `docker compose up` |
| Slow first start | run `docker compose build` before the event, not during it |
| Dataset reports `degraded` | `curl http://localhost:8000/api/v1/demo/status` and inspect `available` |

## Without Docker

Docker is not required for development. Run the stack directly:

```bash
uvicorn backend.main:app --port 8000
cd frontend && npm run build && npm run start
```

The Stage 7.3 checks and recovery assets are generated against this local stack,
so the demo is verified even on a machine without Docker. The compose file is the
shipped, one-command path and is validated statically by the Stage 7.3 tests.
