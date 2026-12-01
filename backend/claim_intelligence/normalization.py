"""Normalization — many phrasings, one canonical claim."""

from __future__ import annotations

from typing import Any

from backend.claim_intelligence.ontology import ClaimAction


def normalize_entities(entities: dict[str, Any]) -> dict[str, Any]:
    """Normalize entity values to canonical forms."""
    normalized: dict[str, Any] = {}
    for key, value in entities.items():
        if value is None or value == "":
            continue
        if key == "currency" and isinstance(value, str):
            normalized[key] = value.lower()
        elif key == "amount":
            number = float(value)
            normalized[key] = int(number) if number.is_integer() else number
        elif key in {"window_days"}:
            normalized[key] = int(value)
        elif key == "policy_version" and isinstance(value, int):
            normalized[key] = f"v{value}"
        elif isinstance(value, str):
            normalized[key] = value.strip()
        else:
            normalized[key] = value
    return normalized


def normalize_action(action: ClaimAction | str) -> ClaimAction:
    """Coerce an action string into the ontology."""
    if isinstance(action, ClaimAction):
        return action
    return ClaimAction(action)
