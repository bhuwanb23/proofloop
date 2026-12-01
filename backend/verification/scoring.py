"""Match scoring.

Every verification produces a match score in [0.0, 1.0]. The score is derived
from the verdict state (and an optional completion ratio for PARTIAL checks),
never from an LLM.
"""

from __future__ import annotations

from backend.verification.models import VerificationState

SCORE_PASS = 1.0
SCORE_STALE = 0.25
SCORE_PARTIAL_DEFAULT = 0.5
SCORE_FAIL = 0.0

VERDICT_RANK = {
    VerificationState.PASS: 0,
    VerificationState.PARTIAL: 1,
    VerificationState.STALE: 2,
    VerificationState.FAIL: 3,
}


def score_for_verdict(verdict: VerificationState) -> float:
    if verdict == VerificationState.PASS:
        return SCORE_PASS
    if verdict == VerificationState.PARTIAL:
        return SCORE_PARTIAL_DEFAULT
    if verdict == VerificationState.STALE:
        return SCORE_STALE
    return SCORE_FAIL


def partial_ratio_from_evidence(evidence: dict) -> float | None:
    """Best-effort completion ratio for a PARTIAL connector result."""
    if not isinstance(evidence, dict):
        return None
    if "changed_claimed_files" in evidence and "claimed_files" in evidence:
        claimed = evidence.get("claimed_files") or []
        changed = evidence.get("changed_claimed_files") or []
        if isinstance(claimed, list) and claimed:
            return round(len(changed) / len(claimed), 2)
    if "missing_rules" in evidence and "rules_checked" in evidence:
        checked = evidence.get("rules_checked") or []
        missing = evidence.get("missing_rules") or []
        total = len(checked) + len(missing)
        if total:
            return round(len(checked) / total, 2)
    return None


def score_for_partial(ratio: float | None) -> float:
    if ratio is None:
        return SCORE_PARTIAL_DEFAULT
    value = max(0.1, min(0.9, float(ratio)))
    return round(value, 2)


def clamp_score(value: float) -> float:
    return max(0.0, min(1.0, float(value)))
