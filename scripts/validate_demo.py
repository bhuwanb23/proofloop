"""Validate the demo dataset used by the golden scenario tests."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "demo"


STAGE_7_1 = {
    "scenario_a_refund_missing": (87, 2, 97.7),
    "scenario_b_policy_drift": (386, 16, 95.8),
    "scenario_c_email_mismatch": (52, 5, 90.4),
}

STAGE_7_1_FILES = {
    "scenario_a_refund_missing": [
        "trace.json",
        "stripe_artifact.json",
        "expected_claims.json",
        "expected_failures.json",
        "expected_recommendation.json",
        "fixed_version/trace.json",
        "fixed_version/stripe_artifact.json",
    ],
    "scenario_b_policy_drift": [
        "trace.json",
        "policy_v3.md",
        "policy_v4.md",
        "policy_metadata.json",
        "expected_claims.json",
        "expected_failures.json",
        "expected_cluster.json",
        "expected_root_cause.json",
        "fixed_version/trace.json",
    ],
    "scenario_c_email_mismatch": [
        "trace.json",
        "email_log.json",
        "expected_claims.json",
        "expected_failures.json",
        "expected_root_cause.json",
        "expected_recommendation.json",
        "fixed_version/trace.json",
        "fixed_version/email_log.json",
    ],
}


STAGE_7_2 = {
    "total_seconds": 150,
    "hard_limit_seconds": 180,
    "featured_scenario": "scenario_b_policy_drift",
    "closing_line": "ProofLoop catches AI failures before your customers do.",
    "locked_metrics": {
        "success_rate_percent": 97,
        "affected_customers": 386,
        "after_failures": 16,
        "improvement_percent": 95.8,
        "customer_failures_prevented": 370,
    },
}

STAGE_7_2_SCREEN_ORDER = [
    "customer_complaint",
    "dashboard",
    "failure_explorer",
    "evidence_viewer",
    "fix_panel",
    "before_after",
]


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def validate_stage_7_1() -> list[str]:
    errors: list[str] = []

    baseline_path = DEMO / "baseline" / "demo_universe.json"
    fixed_path = DEMO / "fixed" / "demo_universe.json"
    for path in (baseline_path, fixed_path):
        if not path.exists():
            errors.append(f"missing {path}")
            continue
        try:
            load_json(path)
        except json.JSONDecodeError as exc:
            errors.append(f"invalid JSON in {path}: {exc}")

    for scenario, (before, after, improvement) in STAGE_7_1.items():
        root = DEMO / scenario
        for relative in STAGE_7_1_FILES[scenario]:
            if not (root / relative).exists():
                errors.append(f"missing Stage 7.1 file {root / relative}")

        failures_path = root / "expected_failures.json"
        if not failures_path.exists():
            continue
        try:
            failures = load_json(failures_path)
        except json.JSONDecodeError as exc:
            errors.append(f"invalid JSON in {failures_path}: {exc}")
            continue

        if failures.get("before_failures") != before:
            errors.append(f"{scenario}: before failure number drifted")
        if failures.get("after_failures") != after:
            errors.append(f"{scenario}: after failure number drifted")
        if failures.get("improvement_percent") != improvement:
            errors.append(f"{scenario}: improvement number drifted")
        if after >= before:
            errors.append(f"{scenario}: after failures must be lower than before")

    return errors


def validate_stage_7_2() -> tuple[list[str], dict | None]:
    errors: list[str] = []
    path = DEMO / "script" / "demo_script.json"
    if not path.exists():
        return [f"missing {path}"], None
    try:
        script = load_json(path)
    except json.JSONDecodeError as exc:
        return [f"invalid JSON in {path}: {exc}"], None

    if script.get("version") != "Stage 7.2":
        errors.append("demo script: wrong version")
    if script.get("deterministic") is not True:
        errors.append("demo script: must be deterministic")
    if script.get("featured_scenario") != STAGE_7_2["featured_scenario"]:
        errors.append("demo script: must tell exactly one story (Policy Drift)")

    if script.get("total_seconds") != STAGE_7_2["total_seconds"]:
        errors.append("demo script: total runtime drifted")
    if script.get("hard_limit_seconds") != STAGE_7_2["hard_limit_seconds"]:
        errors.append("demo script: hard limit drifted")

    acts = script.get("acts", [])
    cursor = 0
    for act in acts:
        if act.get("start_seconds") != cursor:
            errors.append(f"demo script: {act.get('id')} is not contiguous")
        end = act.get("end_seconds", cursor)
        if end <= cursor:
            errors.append(f"demo script: {act.get('id')} has no duration")
        if act.get("duration_seconds") != end - cursor:
            errors.append(f"demo script: {act.get('id')} duration is wrong")
        if not act.get("narration"):
            errors.append(f"demo script: {act.get('id')} has no narration")
        cursor = end

    if cursor != STAGE_7_2["total_seconds"]:
        errors.append("demo script: acts do not add up to 150 seconds")

    screen_order = [entry.get("screen") for entry in script.get("screen_order", [])]
    if screen_order != STAGE_7_2_SCREEN_ORDER:
        errors.append("demo script: screen order drifted")

    metrics = script.get("locked_metrics", {})
    for key, value in STAGE_7_2["locked_metrics"].items():
        if metrics.get(key) != value:
            errors.append(f"demo script: locked metric {key} drifted")

    closing_line = script.get("closing_line")
    if closing_line != STAGE_7_2["closing_line"]:
        errors.append("demo script: closing line drifted")
    closing = next((act for act in acts if act.get("id") == "closing"), None)
    if closing is None:
        errors.append("demo script: missing closing act")
    elif closing["narration"][-1].get("line") != closing_line:
        errors.append("demo script: closing act must end on the closing line")

    if len(script.get("exit_criteria", [])) != 11:
        errors.append("demo script: exit criteria incomplete")

    return errors, script


def validate_stage_7_3() -> list[str]:
    """Validate the Stage 7.3 demo environment contract."""
    errors: list[str] = []

    for name in (
        "DEMO_ENVIRONMENT_SPEC.md",
        "DOCKER_SETUP.md",
        "DEMO_MODES.md",
        "OFFLINE_MODE.md",
        "RECOVERY_PLAN.md",
        "DEMO_CHECKLIST.md",
    ):
        if not (ROOT / "docs" / "product" / name).exists():
            errors.append(f"missing Stage 7.3 doc {name}")

    screenshots = (
        "01-customer-complaint.png",
        "02-dashboard.png",
        "03-failure-explorer.png",
        "04-evidence-viewer.png",
        "05-fix-panel.png",
        "06-before-after.png",
    )
    for name in screenshots:
        if not (DEMO / "screenshots" / name).exists():
            errors.append(f"missing Stage 7.3 screenshot {name}")

    manifest_path = DEMO / "video" / "manifest.json"
    if not manifest_path.exists():
        errors.append(f"missing {manifest_path}")
    else:
        try:
            manifest = load_json(manifest_path)
        except json.JSONDecodeError as exc:
            errors.append(f"invalid JSON in {manifest_path}: {exc}")
            manifest = None
        if manifest is not None:
            if manifest.get("duration_seconds") != 150:
                errors.append("Stage 7.3 backup video is not 150 seconds")
            if not (DEMO / "video" / manifest.get("file", "")).exists():
                errors.append("missing Stage 7.3 backup video")
            if not (DEMO / "video" / manifest.get("pdf", "")).exists():
                errors.append("missing Stage 7.3 walkthrough PDF")

    compose_path = ROOT / "docker-compose.yml"
    if not compose_path.exists():
        errors.append(f"missing {compose_path}")
    else:
        compose = compose_path.read_text(encoding="utf-8")
        if "STRIPE_API_KEY" in compose or "OPENAI_API_KEY" in compose or "ANTHROPIC_API_KEY" in compose:
            errors.append("Stage 7.3 compose still passes external API keys")
        if compose.count("healthcheck:") != 2:
            errors.append("Stage 7.3 compose is missing a healthcheck")
        if "condition: service_healthy" not in compose:
            errors.append("Stage 7.3 compose lacks startup ordering")

    shortcut_route = ROOT / "frontend" / "app" / "open" / "[mode]" / "route.ts"
    if not shortcut_route.exists():
        errors.append("missing Stage 7.3 shortcut route")
    else:
        route_text = shortcut_route.read_text(encoding="utf-8")
        for name, mode in (("healthy", "healthy"), ("policy-drift", "drift"), ("fixed", "fixed")):
            if f'"{name}": "{mode}"' not in route_text and f"{name}: \"{mode}\"" not in route_text:
                errors.append(f"missing Stage 7.3 shortcut {name}")

    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        import check_offline

        if check_offline.main() != 0:
            errors.append("Stage 7.3 offline check failed")
    except Exception as exc:  # noqa: BLE001 - report rather than crash validation
        errors.append(f"Stage 7.3 offline check could not run: {exc}")

    return errors



def validate_stage_7_4() -> list[str]:
    """Validate the Stage 7.4 judge scenario contract."""
    errors: list[str] = []
    docs_dir = ROOT / "docs" / "product"
    required = (
        "JUDGE_PLAYBOOK.md",
        "DEMO_SCORECARD.md",
        "OBJECTION_HANDLING.md",
        "30_SECOND_PITCH.md",
        "150_SECOND_SCRIPT.md",
        "HOSTILE_QA.md",
    )
    for name in required:
        path = docs_dir / name
        if not path.exists():
            errors.append(f"missing Stage 7.4 doc {name}")
            continue
        text = path.read_text(encoding="utf-8")
        if name == "30_SECOND_PITCH.md":
            for fragment in ("It finds AI failures before customers do", "shows why they happened", "proves the fix worked"):
                if fragment not in text:
                    errors.append(f"30_SECOND_PITCH.md missing: {fragment}")
        if name == "OBJECTION_HANDLING.md":
            if "Why not LangSmith?" not in text:
                errors.append("OBJECTION_HANDLING.md missing LangSmith question")
            if "records traces" not in text.lower():
                errors.append("OBJECTION_HANDLING.md missing LangSmith answer")
        if name == "JUDGE_PLAYBOOK.md":
            for label in ("Judge A", "Judge B", "Judge C", "Judge D"):
                if label not in text:
                    errors.append(f"JUDGE_PLAYBOOK.md missing {label}")
            if "Minimum 10 full demo runs" not in text:
                errors.append("JUDGE_PLAYBOOK.md missing rehearsal minimum")
        if name == "DEMO_SCORECARD.md":
            if "45+/50" not in text:
                errors.append("DEMO_SCORECARD.md missing score target")
        if name == "HOSTILE_QA.md":
            if "This is like LangSmith." not in text:
                errors.append("HOSTILE_QA.md missing LangSmith hostile scenario")
    return errors



def validate_stage_8_1() -> list[str]:
    """Validate the Stage 8.1 internal testing contract."""
    errors: list[str] = []
    docs_dir = ROOT / "docs" / "product"
    required = (
        "INTERNAL_TEST_PLAN.md",
        "EXPECTED_OUTPUTS.md",
        "TEST_DATA_MATRIX.md",
        "FAILURE_INJECTION_PLAN.md",
        "DEMO_VALIDATION_CHECKLIST.md",
        "SIGN_OFF_REPORT.md",
    )
    for name in required:
        p = docs_dir / name
        if not p.exists():
            errors.append(f"missing Stage 8.1 doc {name}")
    if not (docs_dir / "SIGN_OFF_REPORT.md").exists():
        return errors
    signoff = (docs_dir / "SIGN_OFF_REPORT.md").read_text(encoding="utf-8")
    if "GO" not in signoff:
        errors.append("SIGN_OFF_REPORT.md missing GO decision")
    return errors



def validate_stage_8_2() -> list[str]:
    """Validate the Stage 8.2 E2E testing contract."""
    errors: list[str] = []
    docs_dir = ROOT / "docs" / "product"
    required = (
        "E2E_TEST_PLAN.md",
        "GOLDEN_SCENARIOS.md",
        "NAVIGATION_TEST_MATRIX.md",
        "DATA_CONSISTENCY_CHECKS.md",
        "PERFORMANCE_REPORT.md",
        "GO_NO_GO_REPORT.md",
    )
    for name in required:
        if not (docs_dir / name).is_file():
            errors.append(f"missing Stage 8.2 doc {name}")
    go = docs_dir / "GO_NO_GO_REPORT.md"
    if go.is_file() and "GO" not in go.read_text(encoding="utf-8"):
        errors.append("GO_NO_GO_REPORT.md missing GO decision")
    return errors



def validate_stage_9_2() -> list[str]:
    """Validate the Stage 9.2 curated screenshot pack."""
    errors: list[str] = []
    docs_dir = ROOT / "docs" / "product"
    for name in ("SCREENSHOT_PACK.md", "SCREENSHOTS.md", "SCREENSHOT_SPEC.md"):
        if not (docs_dir / name).is_file():
            errors.append(f"missing Stage 9.2 doc {name}")
    screenshots = (
        "01-dashboard-hero.png",
        "02-evidence-view.png",
        "03-root-cause.png",
        "04-fix-panel.png",
        "05-before-after.png",
    )
    for name in screenshots:
        if not (DEMO / "screenshots" / name).is_file():
            errors.append(f"missing Stage 9.2 screenshot {name}")
    return errors


def validate_stage_9_3() -> list[str]:
    """Validate the Stage 9.3 demo video spec."""
    errors: list[str] = []
    docs_dir = ROOT / "docs" / "product"
    for name in ("DEMO_VIDEO_SPEC.md", "VIDEO_SPEC.md", "DEMO_VIDEO.md"):
        if not (docs_dir / name).is_file():
            errors.append(f"missing Stage 9.3 doc {name}")
    manifest = DEMO / "video" / "manifest.json"
    if not manifest.is_file():
        errors.append(f"missing {manifest}")
    if not (DEMO / "video" / "demo_backup.mp4").is_file():
        errors.append("missing Stage 9.3 demo video")
    return errors


def validate_stage_9_4() -> list[str]:
    """Validate the Stage 9.4 video production plan."""
    errors: list[str] = []
    docs_dir = ROOT / "docs" / "product"
    for name in ("VIDEO_PRODUCTION_PLAN.md", "DEMO_PRODUCTION_PLAN.md", "PRODUCTION_PLAN.md", "STAGE_9_4_VIDEO.md", "RECORDING_CHECKLIST.md"):
        if not (docs_dir / name).is_file():
            errors.append(f"missing Stage 9.4 doc {name}")
    if not (DEMO / "video" / "demo_backup.mp4").is_file():
        errors.append("missing Stage 9.4 demo video")
    return errors


def validate_stage_9_5() -> list[str]:
    """Validate the Stage 9.5 final submission package."""
    errors: list[str] = []
    docs_dir = ROOT / "docs" / "product"
    for name in ("FINAL_SUBMISSION.md", "SUBMISSION_PACKAGE.md", "DEVPOST_SUBMISSION.md", "FINAL_SUBMISSION_PACKAGE.md"):
        if not (docs_dir / name).is_file():
            errors.append(f"missing Stage 9.5 doc {name}")
    if not (DEMO / "video" / "demo_backup.mp4").is_file():
        errors.append("missing final submission demo video")
    return errors


def validate_stage_9_1() -> list[str]:
    """Validate the Stage 9.1 hackathon narrative contract."""
    errors: list[str] = []
    docs_dir = ROOT / "docs" / "product"
    for name in ("NARRATIVE_LOCK.md", "HACKATHON_NARRATIVE.md"):
        if not (docs_dir / name).is_file():
            errors.append(f"missing Stage 9.1 doc {name}")
    primary = docs_dir / "NARRATIVE_LOCK.md"
    if primary.is_file():
        text = primary.read_text(encoding="utf-8")
        for fragment in ("Problem", "Failure", "ProofLoop", "Result", "386", "95.8%", "confidently wrong", "reality gets the final vote"):
            if fragment not in text:
                errors.append(f"NARRATIVE_LOCK.md missing: {fragment}")
    return errors


def validate_stage_8_4() -> list[str]:
    """Validate the Stage 8.4 scope cleanup contract."""
    errors: list[str] = []
    docs_dir = ROOT / "docs" / "product"
    required = (
        "SCOPE_CLEANUP_REPORT.md",
        "MVP_LOCK.md",
        "DEMO_GOLDEN_PATH.md",
        "V2_BACKLOG.md",
        "SCREEN_REDUCTION_REPORT.md",
        "FINAL_SUBMISSION_CHECKLIST.md",
    )
    for name in required:
        if not (docs_dir / name).is_file():
            errors.append(f"missing Stage 8.4 doc {name}")
    scope = docs_dir / "SCOPE_CLEANUP_REPORT.md"
    if scope.is_file():
        text = scope.read_text(encoding="utf-8")
        for fragment in ("KEEP", "HIDE", "DELETE", "Policy Drift", "386", "95.8%", "one sentence"):
            if fragment not in text:
                errors.append(f"SCOPE_CLEANUP_REPORT.md missing: {fragment}")
    lock = docs_dir / "MVP_LOCK.md"
    if lock.is_file():
        text = lock.read_text(encoding="utf-8")
        if "FROZEN" not in text and "frozen" not in text.lower():
            errors.append("MVP_LOCK.md missing frozen status")
        if "386" not in text:
            errors.append("MVP_LOCK.md missing locked numbers")
    golden = docs_dir / "DEMO_GOLDEN_PATH.md"
    if golden.is_file():
        text = golden.read_text(encoding="utf-8")
        for fragment in ("Customer Complaint", "Policy Drift", "386", "95.8%"):
            if fragment not in text:
                errors.append(f"DEMO_GOLDEN_PATH.md missing: {fragment}")
    screen = docs_dir / "SCREEN_REDUCTION_REPORT.md"
    if screen.is_file():
        text = screen.read_text(encoding="utf-8")
        if "386" not in text and "five" not in text.lower():
            errors.append("SCREEN_REDUCTION_REPORT.md missing screen inventory")
    return errors


def validate_stage_8_3() -> list[str]:
    """Validate the Stage 8.3 judge testing / UAT contract."""
    errors: list[str] = []
    docs_dir = ROOT / "docs" / "product"
    required = (
        "JUDGE_TEST_PLAN.md",
        "COMPREHENSION_SCORECARD.md",
        "CONFUSION_LOG.md",
        "MESSAGING_FIXES.md",
        "TEST_REPORT.md",
    )
    for name in required:
        if not (docs_dir / name).is_file():
            errors.append(f"missing Stage 8.3 doc {name}")
    plan = docs_dir / "JUDGE_TEST_PLAN.md"
    if plan.is_file():
        text = plan.read_text(encoding="utf-8")
        for fragment in ("Group A", "Group B", "Group C", "30 seconds", "LangSmith Test", "Memory Test", "80%"):
            if fragment not in text:
                errors.append(f"JUDGE_TEST_PLAN.md missing: {fragment}")
    scorecard = docs_dir / "COMPREHENSION_SCORECARD.md"
    if scorecard.is_file():
        text = scorecard.read_text(encoding="utf-8")
        if "/50" not in text:
            errors.append("COMPREHENSION_SCORECARD.md missing /50")
        if "45+" not in text:
            errors.append("COMPREHENSION_SCORECARD.md missing 45+ target")
    report = docs_dir / "TEST_REPORT.md"
    if report.is_file():
        text = report.read_text(encoding="utf-8")
        if "PENDING" not in text and "IN PROGRESS" not in text:
            errors.append("TEST_REPORT.md missing pending status")
    return errors



def main() -> int:
    errors: list[str] = []

    expected_path = DEMO / "expected" / "expected_failures.json"
    if not expected_path.exists():
        print(f"missing {expected_path}")
        return 1

    expected = load_json(expected_path)
    scenarios = expected.get("scenarios", [])

    if len(scenarios) != 3:
        errors.append(f"expected 3 scenarios, found {len(scenarios)}")

    claim_failures = 0
    for scenario in scenarios:
        trace_path = ROOT / scenario["trace"]
        if not trace_path.exists():
            errors.append(f"missing trace {trace_path}")
            continue
        trace = load_json(trace_path)
        if not trace.get("spans"):
            errors.append(f"trace has no spans: {trace_path}")
        claim_failures += len(scenario.get("claims", []))

    if claim_failures != expected.get("expected_claim_failures"):
        errors.append(
            f"claim failures mismatch: {claim_failures} != {expected.get('expected_claim_failures')}"
        )

    for scenario_file in (DEMO / "scenarios").glob("*/scenario.json"):
        try:
            load_json(scenario_file)
        except json.JSONDecodeError as exc:
            errors.append(f"invalid JSON in {scenario_file}: {exc}")

    for expected_file in (
        "stripe_scenarios.json",
        "policy_scenarios.json",
        "git_scenarios.json",
        "verification_scenarios.json",
    ):
        path = DEMO / "expected" / expected_file
        if not path.exists():
            errors.append(f"missing {path}")
            continue
        try:
            payload = load_json(path)
        except json.JSONDecodeError as exc:
            errors.append(f"invalid JSON in {path}: {exc}")
            continue
        for scenario in payload.get("scenarios", []):
            root = scenario.get("fixtures_root")
            if root and not (ROOT / root).exists():
                errors.append(
                    f"missing fixture root for {scenario.get('id')}: {root}"
                )

    errors.extend(validate_stage_7_1())

    script_errors, script = validate_stage_7_2()
    errors.extend(script_errors)
    errors.extend(validate_stage_7_3())
    errors.extend(validate_stage_7_4())
    errors.extend(validate_stage_8_1())
    errors.extend(validate_stage_8_2())
    errors.extend(validate_stage_8_3())
    errors.extend(validate_stage_8_4())
    errors.extend(validate_stage_9_1())
    errors.extend(validate_stage_9_2())
    errors.extend(validate_stage_9_3())
    errors.extend(validate_stage_9_4())
    errors.extend(validate_stage_9_5())

    if errors:
        print("Demo dataset validation failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(
        f"Demo dataset OK: {len(scenarios)} scenarios, "
        f"{claim_failures} claim-level failures, "
        f"{expected.get('expected_failure_modes')} failure modes, "
        f"{len(STAGE_7_1)} Stage 7.1 scenarios, "
        f"{script.get('total_seconds')}-second Stage 7.2 script, "
        f"Stage 7.3 demo environment, "
        f"Stage 7.4 judge scenario, "
        f"Stage 8.1 internal testing, "
        f"Stage 8.2 E2E testing, "
        f"Stage 8.3 judge testing, "
        f"Stage 8.4 scope cleanup, "
        f"Stage 9.1 hackathon narrative, "
        f"Stage 9.2 screenshot pack, "
        f"Stage 9.3 demo video, "
        f"Stage 9.4 video production, "
        f"Stage 9.5 final submission."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
