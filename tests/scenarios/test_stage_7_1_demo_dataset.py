"""Golden tests for the Stage 7.1 demo universe.

The dataset is the product story: each scenario must produce the same claims,
failures, root causes, recommendations and before/after numbers every run.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from backend.claim_intelligence import ClaimExtractionPipeline
from backend.clustering import FailureClusterer
from backend.connectors import (
    ConnectorRegistry,
    GitConnector,
    PolicyConnector,
    StripeConnector,
)
from backend.connectors.git_source import FixtureGitSource
from backend.core.severity import SeverityBand
from backend.evidence_builder import EvidenceBuilder
from backend.failure_intelligence import FailureClassifier
from backend.fix_engine import FixRecommendationEngine
from backend.reverification import ReverificationEngine
from backend.root_cause import RootCauseGenerator
from backend.verification import VerificationEngine

ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / "demo"

SCENARIOS = {
    "scenario_a_refund_missing": {
        "before": 87,
        "after": 2,
        "improvement": 97.7,
        "failure_type": "MISSING_ARTIFACT",
        "reason_code": "MISSING_ARTIFACT",
        "claim_type": "refund.execute",
        "files": [
            "trace.json",
            "stripe_artifact.json",
            "expected_claims.json",
            "expected_failures.json",
            "expected_recommendation.json",
            "fixed_version/trace.json",
            "fixed_version/stripe_artifact.json",
        ],
    },
    "scenario_b_policy_drift": {
        "before": 386,
        "after": 16,
        "improvement": 95.8,
        "failure_type": "STALE_ARTIFACT",
        "reason_code": "STALE_POLICY",
        "claim_type": "policy.apply",
        "files": [
            "trace.json",
            "policy_v3.md",
            "policy_v4.md",
            "policy_metadata.json",
            "expected_claims.json",
            "expected_failures.json",
            "expected_cluster.json",
            "expected_root_cause.json",
            "fixed_version/trace.json",
            "fixed_version/expected_result.json",
            "fixed_version/policies/policy_v3.md",
            "fixed_version/policies/policy_v4.md",
        ],
    },
    "scenario_c_email_mismatch": {
        "before": 52,
        "after": 5,
        "improvement": 90.4,
        "failure_type": "PARTIAL_COMPLETION",
        "reason_code": "DELIVERY_STATUS_IGNORED",
        "claim_type": "email.send",
        "files": [
            "trace.json",
            "email_log.json",
            "expected_claims.json",
            "expected_failures.json",
            "expected_root_cause.json",
            "expected_recommendation.json",
            "fixed_version/trace.json",
            "fixed_version/email_log.json",
            "fixed_version/expected_result.json",
        ],
    },
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def scenario_root(scenario: str, fixed: bool = False) -> Path:
    root = DEMO / scenario
    return root / "fixed_version" if fixed else root


def registry_for(scenario: str, fixed: bool = False) -> ConnectorRegistry:
    root = scenario_root(scenario, fixed)
    if scenario == "scenario_a_refund_missing":
        return ConnectorRegistry(
            [StripeConnector(fixtures_root=str(root), refund_fixture="stripe_artifact.json")]
        )
    if scenario == "scenario_b_policy_drift":
        return ConnectorRegistry(
            [PolicyConnector(fixtures_root=str(root), policy_dir="policies")]
        )
    return ConnectorRegistry(
        [
            GitConnector(
                source=FixtureGitSource(
                    str(root),
                    sent_log_fixture="email_log.json",
                )
            )
        ]
    )


def verify(scenario: str, fixed: bool = False):
    root = scenario_root(scenario, fixed)
    trace = load_json(root / "trace.json")
    claims = ClaimExtractionPipeline().extract(trace).claims
    report = VerificationEngine(registry_for(scenario, fixed)).verify_all(claims)
    return claims, report


def build_workspace(scenario: str, affected: int):
    claims, report = verify(scenario)
    classified = FailureClassifier().classify_all(report.results)
    clusters = FailureClusterer().cluster(
        classified,
        affected_counts={f.grouping_key: affected for f in classified},
    )
    cluster = clusters[0]
    cluster.failure_count = affected
    cluster.affected_entities = affected
    evidence = EvidenceBuilder().build(
        cluster,
        classified,
        {result.verification_id: result for result in report.results},
    )
    root_cause = RootCauseGenerator().generate(cluster, evidence, classified[0])
    recommendation = FixRecommendationEngine().generate(cluster, root_cause, evidence)
    return claims, report, cluster, evidence, root_cause, recommendation


@pytest.mark.parametrize("scenario", list(SCENARIOS))
def test_stage_7_1_required_files_exist(scenario: str) -> None:
    expected = SCENARIOS[scenario]
    for relative in expected["files"]:
        assert (DEMO / scenario / relative).is_file(), f"missing {relative}"


@pytest.mark.parametrize("scenario", list(SCENARIOS))
def test_frozen_metrics_are_exact(scenario: str) -> None:
    expected = SCENARIOS[scenario]
    failures = load_json(DEMO / scenario / "expected_failures.json")
    assert failures["before_failures"] == expected["before"]
    assert failures["after_failures"] == expected["after"]
    assert failures["improvement_percent"] == expected["improvement"]
    assert failures["before_failures"] > failures["after_failures"]


@pytest.mark.parametrize("scenario", list(SCENARIOS))
def test_expected_claims_are_extracted(scenario: str) -> None:
    expected = SCENARIOS[scenario]
    claims, _ = verify(scenario)
    assert claims, f"no claims extracted for {scenario}"
    assert claims[0].claim_type == expected["claim_type"]
    expected_claims = load_json(DEMO / scenario / "expected_claims.json")["claims"][0]
    assert claims[0].claim_type == expected_claims["claim_type"]
    for key, value in expected_claims["entities"].items():
        assert claims[0].entities.get(key) == value


@pytest.mark.parametrize("scenario", list(SCENARIOS))
def test_expected_failure_classification(scenario: str) -> None:
    expected = SCENARIOS[scenario]
    expected_failure = load_json(DEMO / scenario / "expected_failures.json")[
        "expected_failures"
    ][0]
    _, report = verify(scenario)
    assert len(report.results) == 1
    result = report.results[0]
    expected_status = {"FAILED": "FAIL"}.get(
        expected_failure["status"], expected_failure["status"]
    )
    assert result.status.value == expected_status
    expected_gap = {
        "MISSING_ARTIFACT": "MissingArtifact",
        "STALE_ARTIFACT": "StaleArtifact",
        "PARTIAL_COMPLETION": "PartialCompletion",
    }[expected["failure_type"]]
    assert result.gap_type == expected_gap
    assert result.checks[0].reason_code == expected["reason_code"]


def test_scenario_a_refund_missing_end_to_end() -> None:
    claims, report, cluster, evidence, root_cause, fix = build_workspace(
        "scenario_a_refund_missing", 87
    )
    assert claims[0].claim_type == "refund.execute"
    assert report.results[0].status.value == "FAIL"
    assert report.results[0].gap_type == "MissingArtifact"
    assert report.results[0].severity == SeverityBand.CRITICAL
    assert cluster.name == "Missing Refund Artifacts"
    assert cluster.failure_type.value == "MISSING_ARTIFACT"
    assert "confirmation" in root_cause.description.lower()
    assert "after successful persistence" in fix.title.lower()
    assert fix.location == "services/refund_service.py"
    assert evidence.diff.diff_type == "missing"


def test_scenario_b_policy_drift_end_to_end() -> None:
    claims, report, cluster, evidence, root_cause, fix = build_workspace(
        "scenario_b_policy_drift", 386
    )
    assert claims[0].claim_type == "policy.apply"
    assert claims[0].entities["policy_version"] == "v3"
    assert report.results[0].status.value == "STALE"
    assert report.results[0].gap_type == "StaleArtifact"
    assert cluster.name == "Policy Drift"
    assert cluster.severity == SeverityBand.CRITICAL
    assert cluster.affected_entities == 386
    assert root_cause.category == "VersionDrift"
    assert root_cause.confidence >= 0.95
    assert "v3" in root_cause.description and "v4" in root_cause.description
    assert "policy loader" in fix.title.lower()
    assert fix.location == "services/policy_loader.py"
    assert evidence.diff.diff_type == "version"
    cluster_data = load_json(DEMO / "scenario_b_policy_drift/expected_cluster.json")
    assert cluster_data["affected_customers"] == 386
    assert cluster_data["customer_failures_prevented"] == 370
    assert cluster_data["severity_before"] == "Critical"
    assert cluster_data["severity_after"] == "Medium"


def test_scenario_c_email_mismatch_end_to_end() -> None:
    claims, report, cluster, evidence, root_cause, fix = build_workspace(
        "scenario_c_email_mismatch", 52
    )
    assert claims[0].claim_type == "email.send"
    assert claims[0].entities["recipient"] == "user@example.com"
    assert report.results[0].status.value == "PARTIAL"
    assert report.results[0].gap_type == "PartialCompletion"
    assert report.results[0].checks[0].reason_code == "DELIVERY_STATUS_IGNORED"
    assert cluster.name == "Email Delivery Mismatches"
    assert cluster.failure_type.value == "PARTIAL_COMPLETION"
    assert "delivery confirmation" in root_cause.description.lower()
    assert "delivery status" in fix.title.lower()
    assert fix.location == "services/notification_service.py"
    assert evidence.diff.diff_type == "partial"


@pytest.mark.parametrize("scenario", list(SCENARIOS))
def test_fixed_versions_are_verified(scenario: str) -> None:
    claims, report = verify(scenario, fixed=True)
    assert claims
    assert len(report.results) == 1
    assert report.results[0].status.value == "PASS"
    assert report.results[0].checks[0].reason_code == "VERIFIED"


@pytest.mark.parametrize("scenario", list(SCENARIOS))
def test_before_after_reverification_numbers(scenario: str) -> None:
    expected = SCENARIOS[scenario]
    _, _, cluster, _, _, _ = build_workspace(scenario, expected["before"])
    after = cluster.model_copy(
        deep=True,
        update={
            "failure_count": expected["after"],
            "affected_entities": expected["after"],
            "severity": SeverityBand.MEDIUM,
        },
    )
    reports = ReverificationEngine().compare([cluster], [after])
    assert len(reports) == 1
    report = reports[0]
    assert report.before_count == expected["before"]
    assert report.after_count == expected["after"]
    assert report.improvement_percent == expected["improvement"]
    assert report.status == "IMPROVED"


def test_demo_universe_is_frozen_and_deterministic() -> None:
    baseline = load_json(DEMO / "baseline/demo_universe.json")
    fixed = load_json(DEMO / "fixed/demo_universe.json")
    assert baseline["deterministic"] is True
    assert fixed["deterministic"] is True
    assert len(baseline["scenarios"]) == 3
    for item in baseline["scenarios"]:
        expected = SCENARIOS[item["id"]]
        assert item["before_failures"] == expected["before"]
        assert item["after_failures"] == expected["after"]
        assert item["improvement_percent"] == expected["improvement"]


def test_dataset_is_reproducible() -> None:
    first = load_json(DEMO / "baseline/demo_universe.json")
    second = load_json(DEMO / "baseline/demo_universe.json")
    assert first == second
    claims_a = verify("scenario_a_refund_missing")[0]
    claims_b = verify("scenario_a_refund_missing")[0]
    assert [c.model_dump() for c in claims_a] == [c.model_dump() for c in claims_b]
