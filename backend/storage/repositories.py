"""Repository interfaces.

Persistence methods are implemented alongside the feature sprints (Stage 3.2+).
This module exists so imports and boundaries are stable from day one.
"""

from __future__ import annotations


class RunRepository:
    """Persistence for VerificationRun."""


class ClaimRepository:
    """Persistence for Claim."""


class ArtifactRepository:
    """Persistence for Artifact."""


class VerificationRepository:
    """Persistence for VerificationResult."""


class FailureRepository:
    """Persistence for FailureMode."""


class FixRepository:
    """Persistence for FixSuggestion."""
