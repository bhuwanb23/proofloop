"""Run the Stage 7.3 pre-demo checklist.

Static checks prove the demo assets exist and are frozen. ``--live`` additionally
talks to a running stack and times every demo screen.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "demo"
DOCS = ROOT / "docs" / "product"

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

SHORTCUTS = {
    "healthy": "healthy",
    "policy-drift": "drift",
    "fixed": "fixed",
}
SCREEN_BUDGET_SECONDS = 1.0
FEATURED_SCENARIO = "scenario_b_policy_drift"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def fetch(url: str, timeout: float = 10) -> tuple[int, bytes, float]:
    request = urllib.request.Request(url, headers={"Cache-Control": "no-store"})
    started = time.perf_counter()
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = response.read()
        status = response.status
    return status, body, time.perf_counter() - started


def post_json(url: str, payload: dict, timeout: float = 15) -> dict:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read())


def static_checks(checks: list[tuple[bool, str, str]]) -> None:
    checks.append(
        (
            all((DOCS / name).is_file() for name in REQUIRED_DOCS),
            "Stage 7.3 docs present",
            f"{len(REQUIRED_DOCS)} files",
        )
    )

    manifest = load_json(DEMO / "datasets" / "manifest.json")
    universe = load_json(DEMO / "baseline" / "demo_universe.json")
    numbers_match = [
        (item["id"], item["before_failures"], item["after_failures"])
        for item in manifest["scenarios"]
    ] == [
        (item["id"], item["before_failures"], item["after_failures"])
        for item in universe["scenarios"]
    ]
    checks.append((numbers_match, "Demo dataset frozen", "3 scenarios"))

    script = load_json(DEMO / "script" / "demo_script.json")
    checks.append(
        (
            script["total_seconds"] == 150 and script["hard_limit_seconds"] == 180,
            "Demo script timing lock",
            f"{script['total_seconds']}s / {script['hard_limit_seconds']}s limit",
        )
    )

    traces = sorted((DEMO / "traces").glob("*.json"))
    published = all(
        (ROOT / "frontend" / "public" / "demo" / "traces" / trace.name).is_file()
        for trace in traces
    )
    checks.append((published, "Demo traces published", f"{len(traces)} files"))

    screenshots = all((DEMO / "screenshots" / name).is_file() for name in SCREENSHOTS)
    checks.append((screenshots, "Backup screenshots", f"{len(SCREENSHOTS)} images"))

    video_manifest = load_json(DEMO / "video" / "manifest.json")
    video_ok = (
        (DEMO / "video" / video_manifest["file"]).is_file()
        and video_manifest["duration_seconds"] == 150
        and (DEMO / "video" / video_manifest["pdf"]).is_file()
    )
    checks.append((video_ok, "Backup video and PDF", "150s"))

    shortcut_route = ROOT / "frontend" / "app" / "open" / "[mode]" / "route.ts"
    shortcut_text = (
        shortcut_route.read_text(encoding="utf-8") if shortcut_route.is_file() else ""
    )
    shortcuts = bool(shortcut_text) and all(
        (f'"{name}": "{mode}"' in shortcut_text)
        or (f'{name}: "{mode}"' in shortcut_text)
        for name, mode in SHORTCUTS.items()
    )
    checks.append((shortcuts, "Demo shortcuts", f"{len(SHORTCUTS)} routes"))

    personas = load_json(DEMO / "personas" / "personas.json")["personas"]
    checks.append((len(personas) == 3, "Demo personas", f"{len(personas)} personas"))

    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    hard_ok = (
        compose.count("healthcheck:") == 2
        and "condition: service_healthy" in compose
        and "STRIPE_API_KEY" not in compose
        and "OPENAI_API_KEY" not in compose
        and "ANTHROPIC_API_KEY" not in compose
    )
    checks.append((hard_ok, "One-command compose", "healthchecks + no keys"))

    # Offline proof is shared with the standalone checker.
    sys.path.insert(0, str(ROOT / "scripts"))
    import check_offline

    offline_ok = check_offline.main() == 0
    checks.append((offline_ok, "Offline operation", "no external hosts"))


def live_checks(
    checks: list[tuple[bool, str, str]],
    frontend: str,
    api: str,
) -> float:
    slowest = 0.0

    status, body, _ = fetch(f"{api}/health")
    health = json.loads(body)
    checks.append(
        (status == 200 and health.get("status") == "ok", "Backend health", api)
    )

    status, body, _ = fetch(f"{api}/api/v1/demo/status")
    demo = json.loads(body)
    ready = (
        status == 200
        and demo.get("status") == "ready"
        and demo.get("offline") is True
        and [s["id"] for s in demo.get("scenarios", [])] == [
            "scenario_a_refund_missing",
            "scenario_b_policy_drift",
            "scenario_c_email_mismatch",
        ]
        and demo.get("demo_script_seconds") == 150
    )
    checks.append((ready, "Demo dataset auto-loaded", demo.get("dataset_version", "")))

    trace = load_json(DEMO / "traces" / "policy_drift.json")
    cluster_payload = post_json(
        f"{api}/api/v1/failures/cluster",
        {"trace": trace, "affected_count": 386},
    )
    clusters = cluster_payload.get("clusters", [])
    cluster_id = clusters[0]["cluster_id"] if clusters else ""
    found = bool(cluster_id) and clusters[0].get("name") == "Policy Drift"
    checks.append((found, "Policy Drift available", cluster_id or "missing"))

    screens = [
        ("Dashboard", f"{frontend}/"),
        ("Failure Explorer", f"{frontend}/failures/{cluster_id}"),
        ("Evidence Viewer", f"{frontend}/evidence/{cluster_id}"),
        ("Fix Panel", f"{frontend}/fixes/{cluster_id}"),
        ("Before/After View", f"{frontend}/before-after/{cluster_id}"),
        ("Shortcut", f"{frontend}/open/policy-drift"),
    ]
    for label, url in screens:
        try:
            status, _, elapsed = fetch(url)
            ok = status == 200 and elapsed < SCREEN_BUDGET_SECONDS
        except (urllib.error.URLError, TimeoutError) as exc:
            ok = False
            elapsed = SCREEN_BUDGET_SECONDS
            print(f"  - {label}: {exc}")
        slowest = max(slowest, elapsed)
        checks.append((ok, f"{label} loads", f"{elapsed * 1000:.0f}ms"))

    return slowest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live",
        action="store_true",
        help="also check a running stack and time every demo screen",
    )
    parser.add_argument("--frontend", default="http://localhost:3000")
    parser.add_argument("--api", default="http://localhost:8000")
    args = parser.parse_args(argv)

    checks: list[tuple[bool, str, str]] = []
    static_checks(checks)
    slowest = 0.0
    if args.live:
        try:
            slowest = live_checks(checks, args.frontend, args.api)
        except (urllib.error.URLError, TimeoutError) as exc:
            checks.append((False, "Live stack reachable", str(exc)))

    failed = [check for check in checks if not check[0]]
    for ok, label, detail in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {label} — {detail}")

    if failed:
        print(f"\nDemo environment FAILED: {len(failed)} of {len(checks)} checks.")
        return 1

    suffix = f", slowest screen {slowest * 1000:.0f}ms" if slowest else ""
    print(f"\nDemo environment OK: {len(checks)}/{len(checks)} checks{suffix}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
