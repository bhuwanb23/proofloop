"""Fix strategy selector for Stage 5.2."""

from __future__ import annotations

from backend.root_cause.models import RootCauseReport

STRATEGY_BY_CATEGORY = {
    "VersionDrift": "Policy Fix",
    "Configuration": "Configuration Fix",
    "MissingIntegration": "Integration Fix",
    "StateSync": "Integration Fix",
    "ImplementationError": "Code Fix",
}


def select_strategy(root_cause: RootCauseReport) -> str:
    return STRATEGY_BY_CATEGORY.get(root_cause.category, "Code Fix")
