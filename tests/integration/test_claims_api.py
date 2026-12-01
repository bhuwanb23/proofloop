"""Claim extraction API integration tests."""

from __future__ import annotations

import json
from pathlib import Path

from backend.main import app
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
TRACES = ROOT / "demo" / "traces"


def load_trace(name: str) -> dict:
    return json.loads((TRACES / name).read_text(encoding="utf-8"))


def test_extract_refund_claim() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/claims/extract", json={"trace": load_trace("refund_failure.json")}
        )
    assert response.status_code == 200
    body = response.json()
    assert len(body["claims"]) == 1
    claim = body["claims"][0]
    assert claim["claim_type"] == "refund.execute"
    assert claim["category"] == "refund"
    assert claim["entities"]["amount"] == 50
    assert claim["entities"]["customer"] == "123"


def test_extract_multiple_claims() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/claims/extract",
            json={"trace": load_trace("git_claim_failure.json")},
        )
    assert response.status_code == 200
    types = {claim["claim_type"] for claim in response.json()["claims"]}
    assert types == {"email.send", "file.modify"}


def test_missing_trace_returns_404() -> None:
    with TestClient(app) as client:
        response = client.post("/api/v1/claims/extract", json={"run_id": "r-1"})
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "RUN_NOT_FOUND"


def test_invalid_trace_returns_400() -> None:
    with TestClient(app) as client:
        response = client.post("/api/v1/claims/extract", json={"trace": {"spans": "nope"}})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_TRACE"
