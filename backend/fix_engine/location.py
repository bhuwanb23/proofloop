"""Location discovery for Stage 5.2."""

from __future__ import annotations

from backend.fix_engine.catalog import TEMPLATES

LOCATION_CONFIDENCE: dict[str, float] = {
    "STALE_POLICY": 0.97,
    "MISSING_ARTIFACT": 0.93,
    "WRONG_FILE": 0.95,
    "MISSING_CODE_CHANGE": 0.90,
    "NOTIFICATION_NOT_FOUND": 0.96,
    "AMOUNT_MISMATCH": 0.92,
}

LOCATION_THRESHOLD = 0.60


def discover_location(reason_code: str | None) -> tuple[str, float]:
    template = TEMPLATES.get(reason_code or "", {})
    location = template.get("location", "src/")
    confidence = LOCATION_CONFIDENCE.get(reason_code or "", 0.70)
    if confidence < LOCATION_THRESHOLD:
        return "unknown", confidence
    return location, confidence
