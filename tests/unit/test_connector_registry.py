"""Connector registry and routing tests."""

from __future__ import annotations

from backend.claim_intelligence.schema import StructuredClaim
from backend.connectors.base import ArtifactConnector
from backend.connectors.registry import ConnectorRegistry
from backend.connectors.schema import ConnectorResult, NormalizedArtifact, RawEvidence
from backend.connectors.testing import build_claim
from backend.core.taxonomy import VerificationStatus


class FakeConnector(ArtifactConnector):
    source = "fake"

    def __init__(self, supported: str) -> None:
        self.supported = supported
        self.calls = 0

    def supports(self, claim: StructuredClaim) -> bool:
        return claim.claim_type == self.supported

    def fetch(self, claim: StructuredClaim) -> RawEvidence:
        return RawEvidence(source="fake", ref="fake", payload={})

    def normalize(self, raw: RawEvidence, claim: StructuredClaim) -> NormalizedArtifact:
        return NormalizedArtifact(
            artifact_id="fake-artifact",
            artifact_type="fake",
            source="fake",
        )

    def verify(
        self, claim: StructuredClaim, artifact: NormalizedArtifact | None
    ) -> ConnectorResult:
        self.calls += 1
        return ConnectorResult(
            status=VerificationStatus.VERIFIED,
            reason="fake verified",
            claim_id=claim.claim_id,
            artifact_id="fake-artifact",
            confidence=1.0,
        )


def test_routes_by_capability() -> None:
    registry = ConnectorRegistry(
        [FakeConnector("refund.execute"), FakeConnector("policy.apply")]
    )
    result = registry.route(build_claim("refund.execute", {"amount": 50}))
    assert result.status == VerificationStatus.VERIFIED
    assert result.reason == "fake verified"


def test_unknown_claim_returns_unknown() -> None:
    registry = ConnectorRegistry([FakeConnector("refund.execute")])
    result = registry.route(build_claim("policy.apply", {"policy_version": "v4"}))
    assert result.status == VerificationStatus.UNKNOWN
    assert "No connector supports" in result.reason


def test_broken_supports_does_not_block_routing() -> None:
    class Broken(FakeConnector):
        def supports(self, claim: StructuredClaim) -> bool:
            raise RuntimeError("boom")

    registry = ConnectorRegistry([Broken("refund.execute"), FakeConnector("refund.execute")])
    result = registry.route(build_claim("refund.execute", {"amount": 50}))
    assert result.status == VerificationStatus.VERIFIED


def test_route_all_processes_every_claim() -> None:
    connector = FakeConnector("refund.execute")
    registry = ConnectorRegistry([connector])
    claims = [
        build_claim("refund.execute", {"amount": 50}, claim_id="c1"),
        build_claim("refund.execute", {"amount": 75}, claim_id="c2"),
    ]
    results = registry.route_all(claims)
    assert len(results) == 2
    assert connector.calls == 2


def test_for_claim_lists_supporting_connectors() -> None:
    registry = ConnectorRegistry([FakeConnector("refund.execute")])
    claim = build_claim("refund.execute", {"amount": 50})
    assert len(registry.for_claim(claim)) == 1


def test_register_adds_connector() -> None:
    registry = ConnectorRegistry()
    registry.register(FakeConnector("policy.apply"))
    assert len(registry.connectors) == 1
