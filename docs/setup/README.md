# Setup

## Prerequisites

- Python 3.11+ (3.13 tested)
- Node.js 20+ (24 tested)
- Git

## Install

```bash
pip install -r backend/requirements.txt
cd frontend && npm install && cd ..
cp .env.example .env   # fill in keys (optional for Stage 3.1)
```

## Run

```bash
# terminal 1
uvicorn backend.main:app --reload --port 8000

# terminal 2
cd frontend && npm run dev
```

- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- UI: http://localhost:3000

## Verify

```bash
pytest
ruff check backend tests
python scripts/validate_demo.py
cd frontend && npm run build
```

## Docker

```bash
docker compose up --build
```

## Environment

See `.env.example`. Stage 3.1 runs without any keys; LLM and Stripe keys are
needed from Stage 3.4 onward.
