"""Artifact connectors — fetch and normalize reality."""

from backend.connectors.base import ArtifactConnector
from backend.connectors.git import GitConnector
from backend.connectors.policy import PolicyConnector
from backend.connectors.stripe import StripeConnector

__all__ = ["ArtifactConnector", "GitConnector", "PolicyConnector", "StripeConnector"]
