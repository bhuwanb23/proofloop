.PHONY: help install backend frontend dev test lint format demo clean

help:
	@echo "ProofLoop — common commands"
	@echo "  make install    Install backend + frontend deps"
	@echo "  make backend    Run FastAPI on :8000"
	@echo "  make frontend   Run Next.js on :3000"
	@echo "  make dev        docker compose up"
	@echo "  make test       Run pytest"
	@echo "  make lint       Ruff + ESLint"
	@echo "  make format     Ruff format + Prettier"
	@echo "  make demo       Seed/validate demo dataset"
	@echo "  make clean      Remove caches and build artifacts"

install:
	pip install -r backend/requirements.txt
	cd frontend && npm install

backend:
	uvicorn backend.main:app --reload --port 8000

frontend:
	cd frontend && npm run dev

dev:
	docker compose up --build

test:
	pytest

lint:
	ruff check backend
	cd frontend && npm run lint

format:
	ruff format backend
	cd frontend && npx prettier --write .

demo:
	python scripts/validate_demo.py

demo-up:
	docker compose up --build -d --wait

demo-check:
	python scripts/demo_check.py

demo-check-live:
	python scripts/demo_check.py --live

demo-assets:
	python scripts/capture_demo_assets.py

demo-offline:
	python scripts/check_offline.py

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache .ruff_cache .next frontend/.next frontend/node_modules
