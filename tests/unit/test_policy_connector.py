"""Policy connector tests."""

from __future__ import annotations

from pathlib import Path

from backend.connectors.policy import PolicyConnector
from backend.connectors.testing import build_claim
from backend.core.taxonomy import FailureType, VerificationStatus

POLICY_V4 = """---
version: v4
effective: 2026-06-01
superseded: null
refund_window_days: 30
---

# Refund Policy v4
"""


def write_policy(root: Path, text: str = POLICY_V4) -> str:
    policies = root / "policies"
    policies.mkdir(parents=True, exist_ok=True)
    (policies / "policy_v4.md").write_text(text, encoding="utf-8")
    return str(root)


def test_stale_policy(tmp_path: Path) -> None:
    claim = build_claim("policy.apply", {"policy_version": "v3", "window_days": 14})
    result = PolicyConnector(write_policy(tmp_path)).run(claim)
    assert result.status == VerificationStatus.STALE
    assert result.failure_type == FailureType.STALE_ARTIFACT


def test_verified_policy(tmp_path: Path) -> None:
    claim = build_claim("policy.apply", {"policy_version": "v4", "window_days": 30})
    result = PolicyConnector(write_policy(tmp_path)).run(claim)
    assert result.status == VerificationStatus.VERIFIED


def test_policy_window_mismatch(tmp_path: Path) -> None:
    claim = build_claim("policy.apply", {"policy_version": "v4", "window_days": 14})
    result = PolicyConnector(write_policy(tmp_path)).run(claim)
    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.POLICY_MISMATCH


def test_missing_policy_is_unknown(tmp_path: Path) -> None:
    claim = build_claim("policy.apply", {"policy_version": "v4"})
    result = PolicyConnector(str(tmp_path)).run(claim)
    assert result.status == VerificationStatus.UNKNOWN
