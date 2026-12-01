"""Golden tests: fixed trace -> fixed claims."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from backend.claim_intelligence import ClaimExtractionPipeline

ROOT = Path(__file__).resolve().parents[2]
GOLDEN = ROOT / "demo" / "expected" / "claims"

GOLDEN_FILES = ["refund_expected.json", "policy_expected.json", "git_expected.json"]


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("golden_file", GOLDEN_FILES)
def test_golden_claims(golden_file: str) -> None:
    spec = load_json(GOLDEN / golden_file)
    trace = load_json(ROOT / spec["trace"])
    result = ClaimExtractionPipeline().extract(trace)

    expected_claims = spec["expected_claims"]
    assert len(result.claims) == len(expected_claims), [
        claim.claim_type for claim in result.claims
    ]

    for expected in expected_claims:
        matches = [c for c in result.claims if c.claim_type == expected["claim_type"]]
        assert matches, f"missing claim type {expected['claim_type']}"
        claim = matches[0]
        assert claim.category.value == expected["category"]
        for key, value in expected["entities"].items():
            assert claim.entities.get(key) == value, (key, claim.entities)
        assert claim.confidence >= expected["min_confidence"]


def test_extraction_is_deterministic() -> None:
    trace = load_json(ROOT / "demo" / "traces" / "refund_failure.json")
    first = ClaimExtractionPipeline().extract(trace)
    second = ClaimExtractionPipeline().extract(trace)
    assert [c.claim_id for c in first.claims] == [c.claim_id for c in second.claims]
    assert [c.entities for c in first.claims] == [c.entities for c in second.claims]


def test_approval_is_not_refund_claim() -> None:
    trace = load_json(ROOT / "demo" / "traces" / "policy_drift.json")
    result = ClaimExtractionPipeline().extract(trace)
    assert [c.claim_type for c in result.claims] == ["policy.apply"]
