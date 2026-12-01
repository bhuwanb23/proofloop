"""Verification engine (Stage 3.7).

The deterministic implementation lives in ``backend.verification``. This module
re-exports it for backwards compatibility with the Stage 3.1 interface.
"""

from backend.verification.engine import VerificationEngine
from backend.verification.models import VerificationResult, VerificationState

__all__ = ["VerificationEngine", "VerificationResult", "VerificationState"]
