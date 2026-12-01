"""Validate the demo dataset used by the golden scenario tests."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "demo"


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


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

    if errors:
        print("Demo dataset validation failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(
        f"Demo dataset OK: {len(scenarios)} scenarios, "
        f"{claim_failures} claim-level failures, "
        f"{expected.get('expected_failure_modes')} failure modes."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
