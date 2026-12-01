"""Golden scenario tests: demo trace -> claims -> connector results."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from backend.claim_intelligence import ClaimExtractionPipeline
from backend.connectors import default_registry

ROOT = Path(__file__).resolve().parents[2]

CASES = [
    (
        "refund_failure.json",
        {("refund.execute", "FAILED", "MISSING_ARTIFACT")},
    ),
    (
        "policy_drift.json",
        {("policy.apply", "STALE", "STALE_ARTIFACT")},
    ),
    (
        "git_claim_failure.json",
        {
            ("email.send", "FAILED", "MISSING_ARTIFACT"),
            ("file.modify", "FAILED", "MISSING_ARTIFACT"),
        },
    ),
]


@pytest.mark.parametrize(("trace_file", "expected"), CASES)
def test_demo_trace_routes_to_expected_results(
    trace_file: str, expected: set[tuple[str, str, str | None]]
) -> None:
    trace = json.loads((ROOT / "demo" / "traces" / trace_file).read_text(encoding="utf-8"))
    claims = ClaimExtractionPipeline().extract(trace).claims
    results = default_registry().route_all(claims)

    pairs = {
        (
            claim.claim_type,
            result.status.value,
            result.failure_type.value if result.failure_type else None,
        )
        for claim, result in zip(claims, results, strict=True)
    }
    assert pairs == expected


def test_every_result_carries_claim_and_reason() -> None:
    trace = json.loads(
        (ROOT / "demo" / "traces" / "git_claim_failure.json").read_text(encoding="utf-8")
    )
    claims = ClaimExtractionPipeline().extract(trace).claims
    results = default_registry().route_all(claims)
    for result in results:
        assert result.claim_id
        assert result.reason
