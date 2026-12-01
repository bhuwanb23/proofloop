"""Connector test harness — one contract suite for every connector."""

from __future__ import annotations

from dataclasses import dataclass

from backend.claim_intelligence.ontology import ACTION_CATEGORY, ClaimAction
from backend.claim_intelligence.schema import StructuredClaim
from backend.connectors.base import ArtifactConnector
from backend.connectors.schema import ConnectorResult
from backend.core.taxonomy import FailureType, VerificationStatus


@dataclass(frozen=True)
class ConnectorCase:
    """A single expected connector outcome."""

    name: str
    claim: StructuredClaim
    expected_status: VerificationStatus
    expected_failure: FailureType | None = None


def build_claim(
    claim_type: str,
    entities: dict,
    claim_id: str = "claim_test",
    actor: str = "test-agent",
    text: str = "",
) -> StructuredClaim:
    """Build a minimal claim for connector tests."""
    action = ClaimAction(claim_type)
    return StructuredClaim(
        claim_id=claim_id,
        claim_type=action.value,
        category=ACTION_CATEGORY[action],
        actor=actor,
        confidence=0.95,
        entities=entities,
        evidence=[],
        source_span="span-1",
        text=text or claim_type,
    )


def run_cases(
    connector: ArtifactConnector, cases: list[ConnectorCase]
) -> list[tuple[str, bool, ConnectorResult]]:
    """Run a connector contract suite and return (name, passed, result) rows."""
    outcomes: list[tuple[str, bool, ConnectorResult]] = []
    for case in cases:
        result = connector.run(case.claim)
        passed = result.status == case.expected_status and (
            case.expected_failure is None or result.failure_type == case.expected_failure
        )
        outcomes.append((case.name, passed, result))
    return outcomes
