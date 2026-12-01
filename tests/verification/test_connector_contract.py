"""Connector contract tests — identical schema and failure isolation."""

from __future__ import annotations

from backend.claim_intelligence.schema import StructuredClaim
from backend.connectors.base import ArtifactConnector
from backend.connectors.git import GitConnector
from backend.connectors.policy import PolicyConnector
from backend.connectors.registry import default_registry
from backend.connectors.schema import ConnectorResult, NormalizedArtifact, RawEvidence
from backend.connectors.stripe import StripeConnector
from backend.connectors.testing import build_claim
from backend.core.taxonomy import VerificationStatus

EXPECTED_FIELDS = {
    "status",
    "failure_type",
    "reason",
    "claim_id",
    "artifact_id",
    "confidence",
    "evidence",
    "reason_code",
    "severity",
}


def demo_results() -> list[ConnectorResult]:
    return [
        StripeConnector().run(
            build_claim("refund.execute", {"amount": 50, "customer": "123"})
        ),
        GitConnector().run(build_claim("file.modify", {"file": "auth.py"})),
        PolicyConnector().run(build_claim("policy.apply", {"policy_version": "v3"})),
    ]


def test_all_connectors_return_identical_schema() -> None:
    for result in demo_results():
        assert set(result.model_dump()) == EXPECTED_FIELDS
        assert isinstance(result.status, VerificationStatus)
        assert result.claim_id
        assert result.reason


def test_default_registry_has_three_connectors() -> None:
    registry = default_registry()
    assert {connector.source for connector in registry.connectors} == {
        "stripe",
        "git",
        "policy",
    }


class ExplodingConnector(ArtifactConnector):
    source = "exploding"

    def supports(self, claim: StructuredClaim) -> bool:
        return True

    def fetch(self, claim: StructuredClaim) -> RawEvidence:
        raise RuntimeError("source is down")

    def normalize(self, raw: RawEvidence, claim: StructuredClaim) -> NormalizedArtifact:
        raise AssertionError("should not be reached")

    def verify(
        self, claim: StructuredClaim, artifact: NormalizedArtifact | None
    ) -> ConnectorResult:
        raise AssertionError("should not be reached")


def test_connector_failure_is_isolated() -> None:
    claim = build_claim("refund.execute", {"amount": 50})
    result = ExplodingConnector().run(claim)
    assert result.status == VerificationStatus.UNKNOWN
    assert "unexpected error" in result.reason


def test_connector_error_returns_unknown() -> None:
    from backend.connectors.base import ConnectorError

    class Unavailable(ExplodingConnector):
        def fetch(self, claim: StructuredClaim) -> RawEvidence:
            raise ConnectorError("source unavailable")

    result = Unavailable().run(build_claim("refund.execute", {"amount": 50}))
    assert result.status == VerificationStatus.UNKNOWN
    assert "source unavailable" in result.reason
