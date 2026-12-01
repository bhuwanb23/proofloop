"""Artifact connector framework — the reality access layer."""

from backend.connectors.base import ArtifactConnector, ConnectorError
from backend.connectors.git import GitConnector
from backend.connectors.policy import PolicyConnector
from backend.connectors.registry import ConnectorRegistry, default_registry
from backend.connectors.schema import ConnectorResult, NormalizedArtifact, RawEvidence
from backend.connectors.stripe import StripeConnector

__all__ = [
    "ArtifactConnector",
    "ConnectorError",
    "ConnectorRegistry",
    "ConnectorResult",
    "GitConnector",
    "NormalizedArtifact",
    "PolicyConnector",
    "RawEvidence",
    "StripeConnector",
    "default_registry",
]
