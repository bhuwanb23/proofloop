"""Demo environment status endpoint (Stage 7.3)."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter

from backend.config import settings

router = APIRouter(tags=["demo"])

ROOT = Path(__file__).resolve().parents[3]
DEMO = ROOT / "demo"


def _load_json(path: Path) -> dict | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def scenario_status() -> list[dict]:
    """Report each demo scenario and whether its frozen artifacts exist."""
    universe = _load_json(DEMO / "baseline" / "demo_universe.json") or {}
    scenarios: list[dict] = []
    for item in universe.get("scenarios", []):
        root = DEMO / item["id"]
        failures = _load_json(root / "expected_failures.json") or {}
        fixed_trace = (root / "fixed_version" / "trace.json").is_file()
        available = (
            (root / "trace.json").is_file()
            and bool(failures)
            and fixed_trace
            and failures.get("before_failures") == item.get("before_failures")
            and failures.get("after_failures") == item.get("after_failures")
        )
        scenarios.append(
            {
                "id": item["id"],
                "failure_mode": item["failure_mode"],
                "before_failures": item["before_failures"],
                "after_failures": item["after_failures"],
                "improvement_percent": item["improvement_percent"],
                "available": available,
            }
        )
    return scenarios


def build_demo_status() -> dict:
    """Build an offline, deterministic readiness payload for the demo."""
    scenarios = scenario_status()
    script = _load_json(DEMO / "script" / "demo_script.json") or {}
    return {
        "status": "ready" if scenarios and all(s["available"] for s in scenarios) else "degraded",
        "offline": True,
        "external_network_required": False,
        "external_llm_required": False,
        "requires_api_keys": False,
        "dataset_version": "Stage 7.1",
        "featured_scenario": script.get("featured_scenario"),
        "demo_script_seconds": script.get("total_seconds"),
        "demo_mode_default": "drift",
        "modes": ["healthy", "drift", "fixed"],
        "scenarios": scenarios,
        "db_backend": "sqlite",
        "llm_strategy": "pre-generated fixtures",
        "studio": settings.app_env,
    }


@router.get("/demo/status")
def demo_status() -> dict:
    """Return demo dataset readiness without touching the network."""
    return build_demo_status()
