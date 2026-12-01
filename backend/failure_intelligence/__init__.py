"""Failure intelligence — classify verification results into meaningful failures."""

from backend.failure_intelligence.classifier import FailureClassifier
from backend.failure_intelligence.models import ClassifiedFailure

__all__ = ["ClassifiedFailure", "FailureClassifier"]
