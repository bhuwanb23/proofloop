"""Stage 7.3 - Demo Environment golden tests."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "product"
DEMO = ROOT / "demo"

REQUIRED_DOCS = (
    "DEMO_ENVIRONMENT_SPEC.md",
    "DOCKER_SETUP.md",
    "DEMO_MODES.md",
    "OFFLINE_MODE.md",
    "RECOVERY_PLAN.md",
    "DEMO_CHECKLIST.md",
)

SCREENSHOTS = (
    "01-customer-complaint.png",
    "02-dashboard.png",
    "03-failure-explorer.png",
    "04-evidence-viewer.png",
    "05-fix-panel.png",
    "06-before-after.png",
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Docs
# ---------------------------------------------------------------------------


def test_stage_7_3_docs_exist() -> None:
    missing = [name for name in REQUIRED_DOCS if not (DOCS / name).is_file()]
    assert not missing, f"Missing Stage 7.3 docs: {missing}"


def test_stage_7_3_docs_mention_one_command() -> None:
    spec = read(DOCS / "DEMO_ENVIRONMENT_SPEC.md")
    assert "docker compose up" in spec
    assert "under 30 seconds" in spec or "< 30 seconds" in spec
    assert "150 seconds" in spec


# ---------------------------------------------------------------------------
# Recovery assets
# ---------------------------------------------------------------------------


def test_stage_7_3_screenshots_exist() -> None:
    missing = [name for name in SCREENSHOTS if not (DEMO / "screenshots" / name).is_file()]
    assert not missing, f"Missing screenshots: {missing}"


def test_stage_7_3_video_and_pdf_exist() -> None:
    manifest = json.loads(read(DEMO / "video" / "manifest.json"))
    assert manifest["duration_seconds"] == 150
    assert manifest["seconds_per_screen"] == 25
    assert (DEMO / "video" / manifest["file"]).is_file()
    assert (DEMO / "video" / manifest["pdf"]).is_file()


def test_stage_7_3_video_duration_is_150_seconds() -> None:
    import cv2

    manifest = json.loads(read(DEMO / "video" / "manifest.json"))
    capture = cv2.VideoCapture(str(DEMO / "video" / manifest["file"]))
    frames = capture.get(cv2.CAP_PROP_FRAME_COUNT)
    fps = capture.get(cv2.CAP_PROP_FPS) or 25
    capture.release()
    duration = frames / fps
    assert abs(duration - 150) < 0.5, f"backup video is {duration}s, expected 150s"


# ---------------------------------------------------------------------------
# Compose contract
# ---------------------------------------------------------------------------


def test_stage_7_3_compose_is_one_command_offline() -> None:
    text = read(ROOT / "docker-compose.yml")
    assert "name: proofloop-demo" in text
    assert "healthcheck:" in text
    assert text.count("healthcheck:") == 2
    assert "condition: service_healthy" in text
    assert "STRIPE_API_KEY" not in text
    assert "OPENAI_API_KEY" not in text
    assert "ANTHROPIC_API_KEY" not in text
    assert "postgres" not in text.lower()
    assert "mongo" not in text.lower()
    assert "redis" not in text.lower()
    assert '"8000:8000"' in text
    assert '"3000:3000"' in text
    assert "proofloop-data" in text


def test_stage_7_3_dockerfiles_are_hardened() -> None:
    backend = read(ROOT / "docker" / "Dockerfile.backend")
    frontend = read(ROOT / "docker" / "Dockerfile.frontend")
    assert "npm ci" in frontend
    assert "NEXT_TELEMETRY_DISABLED" in frontend
    assert "HEALTHCHECK" in backend and "HEALTHCHECK" in frontend
    assert "PYTHONDONTWRITEBYTECODE" in backend
    assert "uvicorn" in backend
    assert "--reload" not in backend


def test_stage_7_3_dockerignore_exists() -> None:
    text = read(ROOT / ".dockerignore")
    assert "node_modules" in text
    assert ".next" in text
    assert "__pycache__" in text
    assert ".env" in text


# ---------------------------------------------------------------------------
# Demo status API
# ---------------------------------------------------------------------------


def test_stage_7_3_demo_status_endpoint() -> None:
    from backend.main import app
    from fastapi.testclient import TestClient

    client = TestClient(app)
    response = client.get("/api/v1/demo/status")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ready"
    assert payload["offline"] is True
    assert payload["external_network_required"] is False
    assert payload["external_llm_required"] is False
    assert payload["demo_script_seconds"] == 150
    assert payload["featured_scenario"] == "scenario_b_policy_drift"
    assert payload["modes"] == ["healthy", "drift", "fixed"]
    assert [s["id"] for s in payload["scenarios"]] == [
        "scenario_a_refund_missing",
        "scenario_b_policy_drift",
        "scenario_c_email_mismatch",
    ]
    assert all(s["available"] is True for s in payload["scenarios"])


# ---------------------------------------------------------------------------
# Shortcuts
# ---------------------------------------------------------------------------


def test_stage_7_3_shortcuts_exist() -> None:
    route = read(ROOT / "frontend" / "app" / "open" / "[mode]" / "route.ts")
    for name, mode in (("healthy", "healthy"), ("policy-drift", "drift"), ("fixed", "fixed")):
        assert f'"{name}": "{mode}"' in route or f"{name}: \"{mode}\"" in route


# ---------------------------------------------------------------------------
# Offline checker
# ---------------------------------------------------------------------------


def test_stage_7_3_offline_checker_passes() -> None:
    sys.path.insert(0, str(ROOT / "scripts"))
    import check_offline

    assert check_offline.main() == 0


# ---------------------------------------------------------------------------
# Healthy trace
# ---------------------------------------------------------------------------


def test_stage_7_3_healthy_trace_verifies_clean() -> None:
    import json

    from backend.claim_intelligence import ClaimExtractionPipeline
    from backend.connectors import ConnectorRegistry, PolicyConnector
    from backend.verification import VerificationEngine

    trace = json.loads(read(DEMO / "traces" / "healthy.json"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    registry = ConnectorRegistry([PolicyConnector(fixtures_root="demo/scenario_b_policy_drift", policy_dir="policies")])
    report = VerificationEngine(registry).verify_all(claims)
    assert report.aggregate_status.value == "PASS"
    assert report.metrics.failed == 0


# ---------------------------------------------------------------------------
# Demo modes
# ---------------------------------------------------------------------------


def test_stage_7_3_mode_presets_match_frozen_numbers() -> None:
    text = read(ROOT / "frontend" / "lib" / "demo-modes.ts")
    assert '"healthy"' in text
    assert '"drift"' in text
    assert '"fixed"' in text
    assert "386" in text
    assert "16" in text


# ---------------------------------------------------------------------------
# Personas and datasets
# ---------------------------------------------------------------------------


def test_stage_7_3_personas_exist() -> None:
    payload = json.loads(read(DEMO / "personas" / "personas.json"))
    personas = payload["personas"]
    assert len(personas) == 3
    assert {p["scenario"] for p in personas} == {
        "scenario_a_refund_missing",
        "scenario_b_policy_drift",
        "scenario_c_email_mismatch",
    }


def test_stage_7_3_datasets_manifest_matches_universe() -> None:
    manifest = json.loads(read(DEMO / "datasets" / "manifest.json"))
    universe = json.loads(read(DEMO / "baseline" / "demo_universe.json"))
    assert [
        (s["id"], s["before_failures"], s["after_failures"])
        for s in manifest["scenarios"]
    ] == [
        (s["id"], s["before_failures"], s["after_failures"])
        for s in universe["scenarios"]
    ]
    assert manifest["featured_scenario"] == "scenario_b_policy_drift"
    assert manifest["deterministic"] is True
    assert manifest["offline"] is True


# ---------------------------------------------------------------------------
# Demo modes doc
# ---------------------------------------------------------------------------


def test_stage_7_3_demo_modes_documented() -> None:
    text = read(DOCS / "DEMO_MODES.md")
    for mode in ("Healthy", "Policy Drift", "Post-Fix"):
        assert mode in text
    assert "/open/policy-drift" in text
    assert "/open/healthy" in text
    assert "/open/fixed" in text
