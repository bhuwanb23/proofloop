# Demo Environment Specification (Stage 7.3)

The demo environment exists to make ProofLoop impossible to fail live. A
hackathon demo should never depend on the internet, cloud APIs, Stripe, GitHub,
OpenAI or Anthropic being available at the moment a judge is watching.

**The golden rule:** the demo starts from `docker compose up` and nothing else. No
`npm install`, no `pip install`, no migrations, no seeding, no second terminal.

## Philosophy

Most hackathon teams demo live APIs, live LLMs and live networks, then lose
because WiFi dies, a rate limit hits or a key expires. ProofLoop demos local UI,
local backend, local dataset, local SQLite and cached outputs. Every click is
already known before the presentation starts.

## Architecture

```
frontend container :3000
        |
        v
backend container :8000
        |
        v
SQLite (named volume)
        |
        v
Frozen demo dataset (demo/)
```

No additional infrastructure. No reverse proxy, no Postgres, no Mongo, no Redis.

## Components

| Container | Serves | Exposed |
|---|---|---|
| Frontend (Next.js) | Dashboard, Explorer, Evidence, Fix, Before/After, `/open/*` | `localhost:3000` |
| Backend (FastAPI) | Verification, failure intelligence, reverification, demo status | `localhost:8000` |
| SQLite | `proofloop.db` inside a named volume | not exposed |

## Startup budget

| Target | Limit |
|---|---|
| Dashboard available | under 30 seconds |
| Hard limit | 60 seconds |

Images are built once before the event (`docker compose build`), so
`docker compose up` only starts containers and waits for healthchecks. The
backend starts in a few seconds; the frontend is already compiled into the image.

## Demo data strategy

Never generate demo data live. Every scenario is preloaded from `demo/`:

- `scenario_a_refund_missing` — 87 → 2, 97.7%
- `scenario_b_policy_drift` — 386 → 16, 95.8% (featured)
- `scenario_c_email_mismatch` — 52 → 5, 90.4%

The backend exposes `GET /api/v1/demo/status`, which proves the dataset is ready,
offline, and needs no API keys or external LLM.

## Demo modes

Three launch modes, documented in [DEMO_MODES.md](./DEMO_MODES.md):

| Mode | Purpose | State |
|---|---|---|
| Healthy | Sales screenshots | 0 critical issues |
| Policy Drift | Hackathon demo (default) | 386 customers affected |
| Post-Fix | Before/After | 16 customers affected |

Direct shortcuts: `/open/healthy`, `/open/policy-drift`, `/open/fixed`.

## Recovery

Four fallbacks exist if the live stack fails: static screenshots, a 150-second
backup video, a PDF walkthrough, and the frozen dataset itself. See
[RECOVERY_PLAN.md](./RECOVERY_PLAN.md).

## Offline mode

The checker `python scripts/check_offline.py` proves the runtime never reaches an
external host. See [OFFLINE_MODE.md](./OFFLINE_MODE.md).

## Acceptance criteria

Stage 7.3 passes when:

- the system starts with `docker compose up`
- the dashboard is available in under 30 seconds
- the demo dataset is auto-loaded
- Policy Drift, Refund Missing and Email Mismatch are all available
- no external dependency is required
- the demo survives internet loss
- backup screenshots exist
- a backup video exists
- every demo screen loads instantly (under 1 second)
- the script can be completed in 150 seconds

## Exit state

```
git clone
    ↓
docker compose up
    ↓
open browser
    ↓
ProofLoop ready
    ↓
Policy Drift loaded
    ↓
386 customers affected
    ↓
run the 150-second demo
```

## Verify

```bash
python scripts/validate_demo.py        # frozen dataset + script contract
python scripts/check_offline.py        # no external hosts
python scripts/demo_check.py           # static pre-demo checklist
python scripts/demo_check.py --live    # screens up and timings
```
