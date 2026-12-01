"""Evidence construction.

Every verification result carries a deterministic evidence list answering:
what was claimed, what reality says, why the gap exists, and how severe it is.
"""

from __future__ import annotations

from typing import Any

from backend.verification.models import (
    CheckOutcome,
    SeverityAssessment,
    VerificationState,
)
from backend.verification.scoring import score_for_verdict


def _scalar_facts(evidence: dict[str, Any]) -> dict[str, Any]:
    facts: dict[str, Any] = {}
    for key in sorted(evidence.keys()):
        value = evidence[key]
        if isinstance(value, (str, int, float, bool)) or value is None:
            if isinstance(value, str) and len(value) > 300:
                continue
            facts[key] = value
    return facts


def build_check_evidence(check: CheckOutcome) -> dict[str, Any]:
    return {
        "source": check.source,
        "verdict": check.verdict,
        "gap_type": check.gap_type,
        "reason_code": check.reason_code,
        "reason": check.reason,
        "artifact_id": check.artifact_id,
        "facts": _scalar_facts(check.evidence),
    }


def build_evidence(
    claim_id: str,
    claim_type: str,
    claim_text: str,
    asserted_status: str,
    checks: list[CheckOutcome],
    governing: CheckOutcome | None,
    gap: str | None,
    severity: SeverityAssessment,
    verdict: str,
) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    index = 1

    items.append(
        {
            "id": f"ev_{index}",
            "kind": "claim",
            "label": "Claimed",
            "source": "claim",
            "value": claim_text,
            "claim_type": claim_type,
            "asserted_status": asserted_status,
        }
    )
    index += 1

    for check in checks:
        items.append(
            {
                "id": f"ev_{index}",
                "kind": "reality",
                "label": "Reality",
                "source": check.source,
                "artifact_id": check.artifact_id,
                "verdict": check.verdict,
                "reason_code": check.reason_code,
                "reason": check.reason,
                "facts": _scalar_facts(check.evidence),
            }
        )
        index += 1

    gap_value = gap if gap is not None else "None"
    items.append(
        {
            "id": f"ev_{index}",
            "kind": "gap",
            "label": "Gap",
            "gap_type": gap_value,
            "detail": governing.reason if governing is not None else "No gap detected.",
            "description": None,
        }
    )
    index += 1

    items.append(
        {
            "id": f"ev_{index}",
            "kind": "severity",
            "label": "Severity",
            "score": severity.score,
            "band": severity.band.value if hasattr(severity.band, "value") else str(severity.band),
            "factors": {
                "impact": severity.impact,
                "frequency": severity.frequency,
                "blast_radius": severity.blast_radius,
            },
            "profile": severity.profile,
        }
    )
    index += 1

    items.append(
        {
            "id": f"ev_{index}",
            "kind": "score",
            "label": "Match score",
            "score": score_for_verdict(VerificationState(verdict)),
        }
    )

    return items
