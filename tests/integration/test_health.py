"""Health endpoint integration tests."""

from __future__ import annotations

from backend.main import app
from fastapi.testclient import TestClient


def test_api_health() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["db"] == "ok"
    assert set(body["connectors"]) == {"stripe", "git", "policy"}


def test_root_health() -> None:
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_skeleton_returns_501_envelope() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/failures")
    assert response.status_code == 501
    assert response.json()["error"]["code"] == "NOT_IMPLEMENTED"
