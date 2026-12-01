"""Common artifact connector interface."""

from __future__ import annotations

from abc import ABC, abstractmethod

from backend.models.entities import Artifact, Claim, VerificationResult


class ArtifactConnector(ABC):
    """Fetch reality for a claim and compare it deterministically."""

    source: str = "unknown"

    @abstractmethod
    def supports(self, claim: Claim) -> bool:
        """Return True if this connector can verify the claim."""

    @abstractmethod
    def fetch(self, claim: Claim) -> Artifact | None:
        """Fetch the artifact for a claim, or None if it does not exist."""

    @abstractmethod
    def normalize(self, artifact: Artifact) -> dict:
        """Return canonical fields used for comparison."""

    @abstractmethod
    def verify(self, claim: Claim, artifact: Artifact | None) -> VerificationResult:
        """Compare claim against artifact. Must be deterministic."""
