"""Verification engine — claim-vs-reality comparison."""

from backend.verification.engine import VerificationEngine
from backend.verification.models import (
    CheckOutcome,
    UnverifiableClaim,
    VerificationMetrics,
    VerificationReport,
    VerificationResult,
    VerificationState,
)

__all__ = [
    "CheckOutcome",
    "UnverifiableClaim",
    "VerificationEngine",
    "VerificationMetrics",
    "VerificationReport",
    "VerificationResult",
    "VerificationState",
]
