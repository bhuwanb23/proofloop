"""Golden tests for the Stage 7.2 demo script.

The demo is a 150-second competition performance, not a product tour. These tests
fail if the script drifts: timings, screen order, the featured story, the frozen
numbers or the closing line.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / "demo"
SCRIPT_PATH = DEMO / "script" / "demo_script.json"

TOTAL_SECONDS = 150
HARD_LIMIT_SECONDS = 180
FEATURED_SCENARIO = "scenario_b_policy_drift"
CLOSING_LINE = "ProofLoop catches AI failures before your customers do."

ACT_WINDOWS = {
    "hook": (0, 20),
    "problem_discovery": (20, 45),
    "investigation": (45, 90),
    "fix": (90, 120),
    "reverification": (120, 140),
    "closing": (140, 150),
}

SCREEN_ORDER = [
    "customer_complaint",
    "dashboard",
    "failure_explorer",
    "evidence_viewer",
    "fix_panel",
    "before_after",
]

LOCKED_METRICS = {
    "success_rate_percent": 97,
    "affected_customers": 386,
    "after_failures": 16,
    "improvement_percent": 95.8,
    "customer_failures_prevented": 370,
}

NEVER_SHOW = [
    "API docs",
    "FastAPI",
    "database",
    "folder structure",
    "JSON payloads",
    "GitHub repository",
    "architecture diagrams",
    "logs",
    "trace trees",
    "raw connectors",
]

TECHNICAL_TERMS = re.compile(
    r"\b(api|apis|fastapi|sqlite|database|postgres|docker|json|github|git|"
    r"architecture|endpoint|endpoints|swagger|logs?|trace|traces|repo|"
    r"repositories|repository|payload|payloads)\b",
    flags=re.IGNORECASE,
)

SUPPORTING_STORY_NUMBERS = ("87", "97.7", "52", "90.4")


def load_script() -> dict:
    return json.loads(SCRIPT_PATH.read_text(encoding="utf-8"))


def acts_by_id() -> dict[str, dict]:
    return {act["id"]: act for act in load_script()["acts"]}


def spoken_text(script: dict) -> list[str]:
    lines = [beat["line"] for act in script["acts"] for beat in act["narration"]]
    lines.append(script["closing_line"])
    return lines


def test_script_file_is_the_stage_7_2_contract() -> None:
    assert SCRIPT_PATH.is_file()
    script = load_script()
    assert script["version"] == "Stage 7.2"
    assert script["deterministic"] is True
    assert script["featured_scenario"] == FEATURED_SCENARIO
    assert script["failure_mode"] == "Policy Drift"


def test_timing_lock_is_exact() -> None:
    script = load_script()
    assert script["total_seconds"] == TOTAL_SECONDS
    assert script["hard_limit_seconds"] == HARD_LIMIT_SECONDS
    assert script["total_seconds"] < script["hard_limit_seconds"]

    acts = script["acts"]
    assert len(acts) == len(ACT_WINDOWS) == 6
    assert [act["id"] for act in acts] == list(ACT_WINDOWS)

    cursor = 0
    for act in acts:
        assert act["start_seconds"] == cursor
        assert act["end_seconds"] > act["start_seconds"]
        assert act["duration_seconds"] == act["end_seconds"] - act["start_seconds"]
        cursor = act["end_seconds"]

    assert cursor == script["total_seconds"]
    assert sum(act["duration_seconds"] for act in acts) == TOTAL_SECONDS


@pytest.mark.parametrize("act_id", list(ACT_WINDOWS))
def test_each_act_matches_its_locked_window(act_id: str) -> None:
    act = acts_by_id()[act_id]
    start, end = ACT_WINDOWS[act_id]
    assert act["start_seconds"] == start
    assert act["end_seconds"] == end
    assert act["duration_seconds"] == end - start


@pytest.mark.parametrize("act_id", list(ACT_WINDOWS))
def test_each_act_has_a_goal_narration_and_reaction(act_id: str) -> None:
    act = acts_by_id()[act_id]
    assert act["goal"].strip()
    assert act["narration"]
    assert act["screens"]
    assert act["audience_reaction"].strip()
    assert act["on_screen"]


@pytest.mark.parametrize("act_id", list(ACT_WINDOWS))
def test_narration_beats_fit_inside_their_act(act_id: str) -> None:
    act = acts_by_id()[act_id]
    start, end = ACT_WINDOWS[act_id]
    previous = -1
    for beat in act["narration"]:
        at = beat["at_seconds"]
        assert beat["line"].strip()
        assert start <= at < end
        assert at > previous
        previous = at

    for pause in act["pauses"]:
        at = pause["at_seconds"]
        assert pause["seconds"] > 0
        assert start <= at <= end
        assert at + pause["seconds"] <= end


def test_no_technical_vocabulary_is_spoken() -> None:
    for line in spoken_text(load_script()):
        match = TECHNICAL_TERMS.search(line)
        assert match is None, f"technical term {match.group(0)!r} in {line!r}"


def test_screen_order_is_locked() -> None:
    screen_order = load_script()["screen_order"]
    assert [entry["step"] for entry in screen_order] == list(
        range(1, len(SCREEN_ORDER) + 1)
    )
    assert [entry["screen"] for entry in screen_order] == SCREEN_ORDER
    assert screen_order[0]["kind"] == "prop"
    assert screen_order[0]["route"] is None
    for entry in screen_order[1:]:
        assert entry["kind"] == "product_screen"
        assert entry["route"].startswith("/")
        assert entry["purpose"].strip()


def test_product_screen_routes_exist_in_the_frontend() -> None:
    for entry in load_script()["screen_order"]:
        if entry["kind"] != "product_screen":
            continue
        route = entry["route"]
        if route == "/":
            page = ROOT / "frontend" / "app" / "page.tsx"
        else:
            segment = route.strip("/").split("/")[0]
            page = ROOT / "frontend" / "app" / segment / "[id]" / "page.tsx"
        assert page.is_file(), f"missing frontend page for {route}"


def test_acts_only_use_screens_from_the_locked_order() -> None:
    script = load_script()
    for act in script["acts"]:
        for screen in act["screens"]:
            assert screen in SCREEN_ORDER
    used: list[str] = []
    for act in script["acts"]:
        for screen in act["screens"]:
            if screen not in used:
                used.append(screen)
    assert used == SCREEN_ORDER


def test_one_story_only() -> None:
    script = load_script()
    assert script["featured_scenario"] == FEATURED_SCENARIO
    text = " ".join(spoken_text(script))
    for number in SUPPORTING_STORY_NUMBERS:
        assert number not in text, f"supporting story number {number} leaked in"
    on_screen = " ".join(
        line for act in script["acts"] for line in act["on_screen"]
    )
    for number in SUPPORTING_STORY_NUMBERS:
        assert number not in on_screen


def test_locked_numbers_match_the_demo_universe() -> None:
    script = load_script()
    metrics = script["locked_metrics"]
    assert metrics == {
        **LOCKED_METRICS,
        "policy_versions": ["v3", "v4"],
        "evidence_effective_date": "November 15",
    }

    baseline = json.loads(
        (DEMO / "baseline" / "demo_universe.json").read_text(encoding="utf-8")
    )
    hero = next(item for item in baseline["scenarios"] if item["id"] == FEATURED_SCENARIO)
    cluster = json.loads(
        (DEMO / FEATURED_SCENARIO / "expected_cluster.json").read_text(encoding="utf-8")
    )
    assert hero["before_failures"] == metrics["affected_customers"]
    assert hero["after_failures"] == metrics["after_failures"]
    assert hero["improvement_percent"] == metrics["improvement_percent"]
    for key, value in LOCKED_METRICS.items():
        assert metrics[key] == value
    assert cluster["affected_customers"] == metrics["affected_customers"]
    assert cluster["customer_failures_prevented"] == metrics["customer_failures_prevented"]
    assert cluster["severity_before"] == "Critical"

    investigation = acts_by_id()["investigation"]["on_screen"]
    assert any("policy_v4.md" in line for line in investigation)
    assert any("November 15" in line for line in investigation)


def test_closing_line_is_last_spoken_beat() -> None:
    script = load_script()
    assert script["closing_line"] == CLOSING_LINE
    closing = acts_by_id()["closing"]
    final_beat = closing["narration"][-1]
    assert final_beat["line"] == CLOSING_LINE
    assert 140 <= final_beat["at_seconds"] < TOTAL_SECONDS
    assert closing["screens"] == ["before_after"]


def test_exit_criteria_never_show_and_demo_kpi_are_complete() -> None:
    script = load_script()
    assert len(script["exit_criteria"]) == 11
    criteria = " ".join(script["exit_criteria"])
    for required in (
        "exactly 150 seconds",
        "One story",
        "One hero failure",
        "One root cause",
        "One fix",
        "One improvement metric",
        "One memorable closing line",
        "Judges can repeat the value proposition",
        "under 30 seconds",
    ):
        assert required in criteria

    assert script["never_show"] == NEVER_SHOW
    assert script["demo_kpi"]["question"]
    assert "one sentence" in script["demo_kpi"]["question"]
    assert "fix worked" in script["demo_kpi"]["desired_answer"]


def test_script_is_reproducible() -> None:
    assert SCRIPT_PATH.read_text(encoding="utf-8") == SCRIPT_PATH.read_text(
        encoding="utf-8"
    )
    assert load_script() == load_script()
