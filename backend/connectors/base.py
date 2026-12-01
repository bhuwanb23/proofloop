"""Universal artifact connector contract.

Every connector implements ``supports``, ``fetch``, ``normalize`` and ``verify``.
``run`` is a template method that isolates failures: a broken connector returns
UNKNOWN instead of crashing the verification pipeline.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from backend.claim_intelligence.schema import StructuredClaim
from backend.connectors.schema import (
    ConnectorResult,
    NormalizedArtifact,
    RawEvidence,
    unknown_result,
)


class ConnectorError(Exception):
    """Raised when a connector cannot reach or read its source."""


class ArtifactConnector(ABC):
    """Fetch reality, normalize it, and compare it to a claim."""

    source: str = "unknown"

    @abstractmethod
    def supports(self, claim: StructuredClaim) -> bool:
        """Return True if this connector can verify the claim."""

    @abstractmethod
    def fetch(self, claim: StructuredClaim) -> RawEvidence | None:
        """Acquire evidence. No judgments are made here."""

    @abstractmethod
    def normalize(
        self, raw: RawEvidence, claim: StructuredClaim
    ) -> NormalizedArtifact | None:
        """Convert source-specific evidence into a universal artifact."""

    @abstractmethod
    def verify(
        self, claim: StructuredClaim, artifact: NormalizedArtifact | None
    ) -> ConnectorResult:
        """Compare the claim against the normalized artifact. Deterministic."""

    def run(self, claim: StructuredClaim) -> ConnectorResult:
        """Execute the connector lifecycle with failure isolation."""
        try:
            raw = self.fetch(claim)
            if raw is None:
                return unknown_result(
                    claim.claim_id,
                    f"{self.source}: artifact source unavailable",
                    self.source,
                )
            artifact = self.normalize(raw, claim)
            if artifact is None:
                return unknown_result(
                    claim.claim_id,
                    f"{self.source}: artifact could not be normalized",
                    self.source,
                )
            return self.verify(claim, artifact)
        except ConnectorError as exc:
            return unknown_result(claim.claim_id, f"{self.source}: {exc}", self.source)
        except Exception as exc:  # noqa: BLE001 - isolation is the point
            return unknown_result(
                claim.claim_id,
                f"{self.source}: unexpected error: {exc}",
                self.source,
            )
