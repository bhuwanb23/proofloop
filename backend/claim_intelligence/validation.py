"""Validation — reject malformed claims and collapse duplicates."""

from __future__ import annotations

from backend.claim_intelligence.ontology import ACTION_CATEGORY, REQUIRED_ENTITIES, ClaimAction
from backend.claim_intelligence.schema import StructuredClaim

DEDUPE_ENTITY_KEYS = (
    "amount",
    "currency",
    "customer",
    "recipient",
    "file",
    "policy_version",
    "window_days",
    "ticket",
    "commit",
)


def missing_entity_groups(action: ClaimAction, entities: dict) -> list[tuple[str, ...]]:
    """Return the required-entity groups that are not satisfied."""
    missing: list[tuple[str, ...]] = []
    for group in REQUIRED_ENTITIES.get(action, ()):
        if not any(entities.get(key) not in (None, "") for key in group):
            missing.append(group)
    return missing


def validate_claim(claim: StructuredClaim) -> tuple[bool, str | None]:
    """Return (is_valid, rejection_reason)."""
    try:
        action = ClaimAction(claim.claim_type)
    except ValueError:
        return False, f"unknown claim type: {claim.claim_type}"

    if action not in ACTION_CATEGORY:
        return False, f"claim type outside MVP scope: {claim.claim_type}"

    missing = missing_entity_groups(action, claim.entities)
    if missing:
        names = " or ".join("/".join(group) for group in missing)
        return False, f"missing required entity: {names}"

    if claim.confidence <= 0:
        return False, "non-positive confidence"

    if not claim.source_span:
        return False, "missing source span"

    return True, None


def dedupe_key(claim: StructuredClaim) -> tuple:
    """Stable identity for collapsing duplicate claims."""
    entities = tuple(
        (key, str(claim.entities[key]))
        for key in DEDUPE_ENTITY_KEYS
        if key in claim.entities
    )
    return (claim.claim_type, entities)


def dedupe_claims(claims: list[StructuredClaim]) -> list[StructuredClaim]:
    """Collapse duplicates, keeping the highest-confidence claim and merging evidence."""
    best: dict[tuple, StructuredClaim] = {}
    for claim in claims:
        key = dedupe_key(claim)
        existing = best.get(key)
        if existing is None:
            best[key] = claim
        elif claim.confidence > existing.confidence:
            claim.evidence = list(dict.fromkeys(existing.evidence + claim.evidence))
            best[key] = claim
        else:
            existing.evidence = list(dict.fromkeys(existing.evidence + claim.evidence))
    return list(best.values())
