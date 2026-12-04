"""Persisted verification run API tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from backend.config import settings
from backend.main import app
from backend.storage.db import init_db
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
TRACE = json.loads(
    (ROOT / "demo" / "traces" / "policy_drift.json").read_text(encoding="utf-8")
)


@pytest.fixture(autouse=True)
def isolated_database(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "database_url", f"sqlite:///{tmp_path / 'runs.db'}")
    init_db()


def test_run_can_be_created_and_used_by_id() -> None:
    with TestClient(app) as client:
        created = client.post(
            "/api/v1/runs",
            json={"name": "Policy drift test", "source": "upload", "trace": TRACE},
        )
        assert created.status_code == 201
        run_id = created.json()["run_id"]

        extracted = client.post("/api/v1/claims/extract", json={"run_id": run_id})
        assert extracted.status_code == 200
        assert extracted.json()["run_id"] == run_id
        assert extracted.json()["claims"][0]["claim_type"] == "policy.apply"

        verified = client.post(
            "/api/v1/verify",
            headers={"Idempotency-Key": "verify-run-1"},
            json={"run_id": run_id},
        )
        assert verified.status_code == 200
        assert verified.json()["run_id"] == run_id
        replayed_verify = client.post(
            "/api/v1/verify",
            headers={"Idempotency-Key": "verify-run-1"},
            json={"run_id": run_id},
        )
        assert replayed_verify.status_code == 200
        assert replayed_verify.json() == verified.json()

        clustered = client.post(
            "/api/v1/failures/cluster",
            json={"run_id": run_id, "affected_count": 386},
        )
        assert clustered.status_code == 200
        assert clustered.json()["clusters"]

        detail = client.get(f"/api/v1/runs/{run_id}")
        assert detail.status_code == 200
        assert detail.json()["status"] == "completed"
        assert detail.json()["metrics"]["claims_processed"] == 1


def test_idempotency_replays_and_rejects_conflicting_requests() -> None:
    headers = {"Idempotency-Key": "create-run-1"}
    with TestClient(app) as client:
        first = client.post(
            "/api/v1/runs",
            headers=headers,
            json={"name": "Idempotent", "source": "upload", "trace": TRACE},
        )
        replayed = client.post(
            "/api/v1/runs",
            headers=headers,
            json={"name": "Idempotent", "source": "upload", "trace": TRACE},
        )
        conflict = client.post(
            "/api/v1/runs",
            headers=headers,
            json={"name": "Different", "source": "upload", "trace": TRACE},
        )
    assert first.status_code == replayed.status_code == 201
    assert first.json()["run_id"] == replayed.json()["run_id"]
    assert conflict.status_code == 409
    assert conflict.json()["error"]["code"] == "IDEMPOTENCY_CONFLICT"


def test_cursor_paginates_runs() -> None:
    with TestClient(app) as client:
        for name in ("First", "Second"):
            response = client.post(
                "/api/v1/runs",
                json={"name": name, "source": "upload", "trace": TRACE},
            )
            assert response.status_code == 201

        first_page = client.get("/api/v1/runs?limit=1")
        assert first_page.status_code == 200
        cursor = first_page.json()["next_cursor"]
        assert cursor

        second_page = client.get(f"/api/v1/runs?limit=1&cursor={cursor}")
    assert second_page.status_code == 200
    assert len(second_page.json()["runs"]) == 1
    assert second_page.json()["runs"][0]["run_id"] != first_page.json()["runs"][0]["run_id"]


def test_demo_run_loads_seeded_trace_and_can_reverify() -> None:
    with TestClient(app) as client:
        created = client.post(
            "/api/v1/runs",
            json={"name": "Featured demo", "source": "demo"},
        )
        assert created.status_code == 201
        run_id = created.json()["run_id"]

        reverified = client.post(
            f"/api/v1/runs/{run_id}/reverify",
            json={"variant": "fixed"},
        )
        assert reverified.status_code == 200
        body = reverified.json()
        assert body["run_id"] == run_id
        assert body["after"]["failures"] == 0
        assert body["improvement_pct"] == 100.0


def test_conflicting_run_and_inline_trace_is_rejected() -> None:
    with TestClient(app) as client:
        created = client.post(
            "/api/v1/runs",
            json={"name": "Ambiguous", "source": "upload", "trace": TRACE},
        )
        run_id = created.json()["run_id"]
        response = client.post(
            "/api/v1/verify",
            json={"run_id": run_id, "trace": TRACE},
        )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "AMBIGUOUS_INPUT"


def test_unknown_run_returns_canonical_not_found() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/runs/does-not-exist")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "RUN_NOT_FOUND"
