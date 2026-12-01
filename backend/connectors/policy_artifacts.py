"""Normalized policy artifacts — the universal policy domain model.

A policy is an artifact, not a document. Parsers convert Markdown, JSON and YAML
into ``PolicyArtifact``; the verification engine never sees a raw policy file.

The model has three layers:

* metadata — policy id, version, status, effective date, author
* rules    — machine-verifiable rule values (e.g. ``refund_window = 30 days``)
* decisions — allowed / denied / conditional outcomes derived from the rules
"""

from __future__ import annotations

import re
from typing import Any

from pydantic import BaseModel, Field

# Human aliases that all normalize to the same machine rule.
RULE_ALIASES = {
    "refund_window_days": "refund_window",
    "refund_window_day": "refund_window",
    "refund_period_days": "refund_window",
    "return_window_days": "refund_window",
    "return_window": "refund_window",
}

_UNIT_SUFFIX = re.compile(r"_(?:days?|hours?)$")
_VALUE_WITH_UNIT = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*(days?|hours?)\s*$", re.IGNORECASE)


def normalize_rule_key(key: str) -> str:
    """Normalize a human rule name to its canonical machine key."""
    slug = re.sub(r"[^a-z0-9]+", "_", str(key).strip().lower()).strip("_")
    slug = RULE_ALIASES.get(slug, slug)
    return _UNIT_SUFFIX.sub("", slug) or slug


def normalize_rule_value(value: Any, unit: str | None = None) -> tuple[Any, str | None]:
    """Coerce a rule value and infer its unit from strings like ``"30 days"``."""
    if isinstance(value, bool) or value is None:
        return value, unit

    if isinstance(value, str):
        text = value.strip()
        with_unit = _VALUE_WITH_UNIT.match(text)
        if with_unit:
            number = float(with_unit.group(1))
            resolved = int(number) if number.is_integer() else number
            inferred = "days" if with_unit.group(2).lower().startswith("day") else "hours"
            return resolved, unit or inferred

        lowered = text.lower()
        if lowered in {"null", "none", "~", ""}:
            return None, unit
        if lowered in {"true", "false"}:
            return lowered == "true", unit
        try:
            number = float(text)
        except ValueError:
            return text, unit
        return (int(number) if number.is_integer() else number), unit

    return value, unit


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


class PolicyRule(BaseModel):
    """One machine-verifiable policy rule."""

    rule: str
    value: Any = None
    unit: str | None = None
    description: str = ""
    required: bool = True


class PolicyDecision(BaseModel):
    """One allowed / denied / conditional decision produced by the rules."""

    outcome: str
    condition: str = ""
    description: str = ""


class PolicyArtifact(BaseModel):
    """Universal policy representation shared by every policy format."""

    artifact_id: str
    artifact_type: str = "policy"
    policy_id: str
    version: str = "unknown"
    status: str = "unknown"  # active | superseded | draft | unknown
    effective_date: str | None = None
    superseded_date: str | None = None
    author: str | None = None
    format: str = "markdown"
    source_ref: str = ""
    rules: list[PolicyRule] = Field(default_factory=list)
    decisions: list[PolicyDecision] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)

    def rule(self, key: str) -> PolicyRule | None:
        """Return a rule by canonical or alias key."""
        target = normalize_rule_key(key)
        for rule in self.rules:
            if rule.rule == target:
                return rule
        return None

    def rule_value(self, key: str) -> Any:
        rule = self.rule(key)
        return rule.value if rule is not None else None

    @property
    def rule_keys(self) -> list[str]:
        return [rule.rule for rule in self.rules]

    def evaluate(self, customer_days: Any) -> str | None:
        """Return ``allowed`` / ``denied`` for an order age, or None if unknown.

        The MVP policy model is a refund window: orders at or inside the window
        are allowed, orders outside it are denied. No LLM is involved.
        """
        window = _number(self.rule_value("refund_window"))
        age = _number(customer_days)
        if window is None or age is None:
            return None
        return "allowed" if age <= window else "denied"

    @classmethod
    def build(
        cls,
        *,
        policy_id: str,
        version: str,
        status: str,
        effective_date: str | None = None,
        superseded_date: str | None = None,
        author: str | None = None,
        fmt: str = "markdown",
        source_ref: str = "",
        rules: list[PolicyRule] | None = None,
        decisions: list[PolicyDecision] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> PolicyArtifact:
        return cls(
            artifact_id=f"policy:{policy_id}:{version}",
            policy_id=policy_id,
            version=version,
            status=status,
            effective_date=effective_date,
            superseded_date=superseded_date,
            author=author,
            format=fmt,
            source_ref=source_ref,
            rules=rules or [],
            decisions=decisions or [],
            metadata=metadata or {},
        )
