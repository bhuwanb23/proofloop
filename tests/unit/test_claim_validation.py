"""Validation unit tests."""

from __future__ import annotations

from typing import Any

from backend.claim_intelligence.schema import StructuredClaim
from backend.claim_intelligence.validation import dedupe_claims, validate_claim
from backend.core.taxonomy import ClaimType


def make_claim(**overrides: Any) -> StructuredClaim:
    base: dict[str, Any] = {
        "claim_id": "claim_1",
        "claim_type": "refund.execute",
        "category": ClaimType.REFUND,
        "actor": "support-agent",
        "confidence": 0.95,
        "entities": {"amount": 50},
        "evidence": ["span-1: refunded"],
        "source_span": "span-1",
        "text": "Refunded $50.",
    }
    base.update(overrides)
    return StructuredClaim(**base)


def test_valid_claim_passes() -> None:
    ok, reason = validate_claim(make_claim())
    assert ok
    assert reason is None


def test_missing_required_entity_rejected() -> None:
    ok, reason = validate_claim(make_claim(entities={}))
    assert not ok
    assert "missing required entity" in (reason or "")


def test_unknown_type_rejected() -> None:
    ok, reason = validate_claim(make_claim(claim_type="deployment.complete"))
    assert not ok
    assert "unknown claim type" in (reason or "")


def test_missing_source_span_rejected() -> None:
    ok, reason = validate_claim(make_claim(source_span=""))
    assert not ok
    assert "source span" in (reason or "")


def test_dedupe_keeps_highest_confidence() -> None:
    low = make_claim(claim_id="low", confidence=0.95)
    high = make_claim(claim_id="high", confidence=0.99)
    deduped = dedupe_claims([low, high])
    assert len(deduped) == 1
    assert deduped[0].claim_id == "high"


def test_dedupe_keeps_distinct_entities() -> None:
    first = make_claim(claim_id="a", entities={"amount": 50})
    second = make_claim(claim_id="b", entities={"amount": 75})
    assert len(dedupe_claims([first, second])) == 2
