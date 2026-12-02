"""Verification plan builder for Stage 5.2."""

from __future__ import annotations

from backend.fix_engine.catalog import TEMPLATES


def build_verification_steps(reason_code: str | None) -> list[str]:
    template = TEMPLATES.get(reason_code or "", {})
    return list(template.get("verification", ["Re-run verification and confirm failure count drops."]))
