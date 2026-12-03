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

    if errors:
        print("Demo dataset validation failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(
        f"Demo dataset OK: {len(scenarios)} scenarios, "
        f"{claim_failures} claim-level failures, "
        f"{expected.get('expected_failure_modes')} failure modes, "
        f"{len(STAGE_7_1)} Stage 7.1 scenarios."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
