"""Policy connector tests — version, rule and decision verification."""

from __future__ import annotations

import json
from pathlib import Path

from backend.connectors.policy import PolicyConnector
from backend.connectors.testing import build_claim
from backend.core.severity import SeverityBand
from backend.core.taxonomy import FailureType, VerificationStatus

POLICY_V4 = """---
version: v4
effective: 2026-06-01
superseded: null
refund_window_days: 30
---

# Refund Policy v4
"""

POLICY_V4_WITH_FRAUD = """---
version: v4
effective: 2026-06-01
superseded: null
refund_window_days: 30
fraud_check: required
---

# Refund Policy v4
"""

POLICY_V3 = """---
version: v3
effective: 2026-01-01
superseded: 2026-06-01
refund_window_days: 14
---

# Refund Policy v3
"""


def write_policy(root: Path, text: str = POLICY_V4, name: str = "policy_v4.md") -> str:
    policies = root / "policies"
    policies.mkdir(parents=True, exist_ok=True)
    (policies / name).write_text(text, encoding="utf-8")
    return str(root)


def write_json_policy(root: Path, payload: dict, name: str = "policy_v4.json") -> str:
    policies = root / "policies"
    policies.mkdir(parents=True, exist_ok=True)
    (policies / name).write_text(json.dumps(payload), encoding="utf-8")
    return str(root)


def test_stale_policy(tmp_path: Path) -> None:
    claim = build_claim("policy.apply", {"policy_version": "v3", "window_days": 14})
    result = PolicyConnector(write_policy(tmp_path)).run(claim)

    assert result.status == VerificationStatus.STALE
    assert result.failure_type == FailureType.STALE_ARTIFACT
    assert result.reason_code == "STALE_POLICY"
    assert result.severity == SeverityBand.CRITICAL
    assert result.evidence["policy_version"] == "v4"
    assert result.evidence["claim_version"] == "v3"


def test_verified_policy(tmp_path: Path) -> None:
    claim = build_claim("policy.apply", {"policy_version": "v4", "window_days": 30})
    result = PolicyConnector(write_policy(tmp_path)).run(claim)

    assert result.status == VerificationStatus.VERIFIED
    assert result.reason_code == "VERIFIED"
    assert result.artifact_id == "policy:refund_policy:v4"


def test_policy_window_mismatch(tmp_path: Path) -> None:
    claim = build_claim("policy.apply", {"policy_version": "v4", "window_days": 14})
    result = PolicyConnector(write_policy(tmp_path)).run(claim)

    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.POLICY_MISMATCH
    assert result.reason_code == "RULE_MISMATCH"
    assert result.severity == SeverityBand.CRITICAL
    assert result.evidence["active_rule_value"] == 30
    assert result.evidence["claimed_rule_value"] == 14


def test_minor_rule_variance_is_medium(tmp_path: Path) -> None:
    claim = build_claim("policy.apply", {"policy_version": "v4", "window_days": 28})
    result = PolicyConnector(write_policy(tmp_path)).run(claim)

    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "MINOR_RULE_VARIANCE"
    assert result.severity == SeverityBand.MEDIUM


def test_missing_policy(tmp_path: Path) -> None:
    claim = build_claim("policy.apply", {"policy_version": "v4"})
    result = PolicyConnector(str(tmp_path)).run(claim)

    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.MISSING_ARTIFACT
    assert result.reason_code == "MISSING_POLICY"
    assert result.severity == SeverityBand.HIGH
    assert result.evidence["found"] is False


def test_superseded_only_policy_is_missing(tmp_path: Path) -> None:
    claim = build_claim("policy.apply", {"policy_version": "v3"})
    result = PolicyConnector(write_policy(tmp_path, POLICY_V3, "policy_v3.md")).run(claim)

    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "MISSING_POLICY"


def test_wrong_decision(tmp_path: Path) -> None:
    claim = build_claim(
        "policy.apply",
        {"policy_version": "v4", "customer_days": 20, "decision": "denied"},
    )
    result = PolicyConnector(write_policy(tmp_path)).run(claim)

    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.POLICY_MISMATCH
    assert result.reason_code == "DECISION_MISMATCH"
    assert result.severity == SeverityBand.CRITICAL
    assert result.evidence["expected_decision"] == "allowed"
    assert result.evidence["claimed_decision"] == "denied"


def test_policy_violation(tmp_path: Path) -> None:
    claim = build_claim(
        "policy.apply",
        {"policy_version": "v4", "customer_days": 45, "decision": "approved"},
    )
    result = PolicyConnector(write_policy(tmp_path)).run(claim)

    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "POLICY_VIOLATION"
    assert result.severity == SeverityBand.CRITICAL
    assert result.evidence["expected_decision"] == "denied"


def test_partial_policy_usage(tmp_path: Path) -> None:
    claim = build_claim(
        "policy.apply",
        {"policy_version": "v4", "rules_checked": ["refund_window"]},
    )
    result = PolicyConnector(write_policy(tmp_path, POLICY_V4_WITH_FRAUD)).run(claim)

    assert result.status == VerificationStatus.PARTIAL
    assert result.failure_type == FailureType.PARTIAL_COMPLETION
    assert result.reason_code == "PARTIAL_POLICY"
    assert result.severity == SeverityBand.HIGH
    assert result.evidence["missing_rules"] == ["fraud_check"]


def test_metadata_mismatch(tmp_path: Path) -> None:
    claim = build_claim("policy.apply", {"policy_id": "shipping_policy"})
    result = PolicyConnector(write_policy(tmp_path)).run(claim)

    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.WRONG_ARTIFACT
    assert result.reason_code == "METADATA_MISMATCH"
    assert result.severity == SeverityBand.LOW


def test_indirect_refund_claim_detects_decision_drift(tmp_path: Path) -> None:
    claim = build_claim(
        "refund.execute",
        {"amount": 50, "customer_days": 20, "decision": "denied"},
    )
    connector = PolicyConnector(write_policy(tmp_path))
    result = connector.run(claim)

    assert connector.supports(claim)
    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "DECISION_MISMATCH"


def test_plain_refund_claim_is_not_a_policy_claim() -> None:
    claim = build_claim("refund.execute", {"amount": 50, "customer": "123"})
    assert not PolicyConnector("demo").supports(claim)


def test_json_policy_source(tmp_path: Path) -> None:
    root = write_json_policy(
        tmp_path,
        {
            "policy_id": "refund_policy",
            "version": "v4",
            "status": "active",
            "effective_date": "2026-06-01",
            "rules": {"refund_window": "30 days"},
        },
    )
    claim = build_claim("policy.apply", {"policy_version": "v4", "window_days": 30})
    result = PolicyConnector(root).run(claim)

    assert result.status == VerificationStatus.VERIFIED


def test_yaml_policy_source(tmp_path: Path) -> None:
    policies = tmp_path / "policies"
    policies.mkdir()
    (policies / "policy_v4.yaml").write_text(
        """policy_id: refund_policy
version: v4
status: active
effective_date: 2026-06-01
rules:
  refund_window: 30 days
""",
        encoding="utf-8",
    )
    claim = build_claim("policy.apply", {"policy_version": "v4", "window_days": 30})
    result = PolicyConnector(str(tmp_path)).run(claim)

    assert result.status == VerificationStatus.VERIFIED


def test_policy_claim_without_context_verifies_active_policy(tmp_path: Path) -> None:
    claim = build_claim("policy.validate", {})
    result = PolicyConnector(write_policy(tmp_path)).run(claim)

    assert result.status == VerificationStatus.VERIFIED
