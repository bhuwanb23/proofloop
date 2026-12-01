"""Policy parser tests — Markdown, JSON and YAML normalize to one artifact."""

from __future__ import annotations

from pathlib import Path

from backend.connectors.policy_artifacts import (
    PolicyArtifact,
    normalize_rule_key,
    normalize_rule_value,
)
from backend.connectors.policy_parser import parse_policy

ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / "demo"


def read_demo(relative: str) -> str:
    return (DEMO / relative).read_text(encoding="utf-8")


def test_markdown_v4_normalizes() -> None:
    artifact = parse_policy(read_demo("policies/policy_v4.md"), ref="policies/policy_v4.md")

    assert isinstance(artifact, PolicyArtifact)
    assert artifact.policy_id == "refund_policy"
    assert artifact.version == "v4"
    assert artifact.status == "active"
    assert artifact.effective_date == "2026-06-01"
    assert artifact.rule_value("refund_window") == 30
    assert artifact.rule_value("refund_window_days") == 30
    assert artifact.rule("refund_window").unit == "days"
    assert [decision.outcome for decision in artifact.decisions] == ["allowed", "denied"]


def test_markdown_v3_is_superseded() -> None:
    artifact = parse_policy(read_demo("policies/policy_v3.md"), ref="policies/policy_v3.md")

    assert artifact is not None
    assert artifact.version == "v3"
    assert artifact.status == "superseded"
    assert artifact.superseded_date == "2026-06-01"
    assert artifact.rule_value("refund_window") == 14


def test_markdown_heading_and_prose_without_front_matter() -> None:
    text = """# Refund Policy v4

Customers may request a refund within **30 days** of purchase.
"""
    artifact = parse_policy(text, ref="policy_v4.md")

    assert artifact is not None
    assert artifact.policy_id == "refund_policy"
    assert artifact.version == "v4"
    assert artifact.rule_value("refund_window") == 30


def test_markdown_bullet_rules() -> None:
    text = """---
version: v2
---
# Shipping Policy v2

- shipping_window: 5 days
"""
    artifact = parse_policy(text, ref="shipping.md")

    assert artifact is not None
    assert artifact.rule_value("shipping_window") == 5
    assert artifact.rule("shipping_window").unit == "days"


def test_json_and_yaml_normalize_to_the_same_rule() -> None:
    json_artifact = parse_policy(read_demo("policies/formats/refund_policy.json"))
    yaml_artifact = parse_policy(read_demo("policies/formats/refund_policy.yaml"))

    assert json_artifact is not None
    assert yaml_artifact is not None
    for artifact in (json_artifact, yaml_artifact):
        assert artifact.policy_id == "refund_policy"
        assert artifact.version == "v4"
        assert artifact.status == "active"
        assert artifact.rule_value("refund_window") == 30
        assert artifact.rule("refund_window").unit == "days"
        assert artifact.rule_value("fraud_check") == "required"


def test_rule_aliases_normalize() -> None:
    assert normalize_rule_key("refund_window_days") == "refund_window"
    assert normalize_rule_key("Refund Window") == "refund_window"
    assert normalize_rule_value("30 days") == (30, "days")
    assert normalize_rule_value("14") == (14, None)


def test_empty_document_is_not_a_policy() -> None:
    assert parse_policy("") is None
    assert parse_policy("   \n") is None


def test_non_policy_markdown_is_rejected() -> None:
    text = "# No policy documents\n\nThis directory intentionally contains no policy.\n"
    assert parse_policy(text, ref="policies/README.md") is None


def test_malformed_json_is_rejected() -> None:
    assert parse_policy("{not json", ref="policy.json", fmt="json") is None


def test_unsupported_format_is_rejected() -> None:
    assert parse_policy("version: v4", ref="policy.pdf", fmt="pdf") is None
