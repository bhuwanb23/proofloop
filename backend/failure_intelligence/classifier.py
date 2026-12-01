"""Failure classifier (Stage 4.1).

Transforms a ``VerificationResult`` into a ``ClassifiedFailure`` with a
canonical failure type, human-readable summary, confidence and evidence.
"""

from __future__ import annotations

from collections.abc import Iterable

from backend.core.severity import SeverityBand
from backend.failure_intelligence.models import ClassifiedFailure
from backend.failure_intelligence.summaries import build_summary
from backend.failure_intelligence.taxonomy import failure_type_for_gap
from backend.verification.models import VerificationResult, VerificationState


class FailureClassifier:
    """Deterministic claim-vs-reality failure classification."""

    def classify(self, result: VerificationResult) -> ClassifiedFailure | None:
        if result.status == VerificationState.PASS:
            return None

        failure_type = failure_type_for_gap(result.gap_type)

        governing = result.checks[0] if result.checks else None
        reason_code = governing.reason_code if governing is not None else None
        source = governing.source if governing is not None else (result.sources[0] if result.sources else "")

        summary = build_summary(result)

        affected = None
        # Best-effort affected-count hint from evidence (Stage 4.2 refines).
        for check in result.checks:
            ev = check.evidence if hasattr(check, "evidence") else {}
            if isinstance(ev, dict):
                for key in ("affected", "customers_affected", "decisions_affected"):
                    val = ev.get(key)
                    if isinstance(val, int):
                        affected = val

        return ClassifiedFailure(
            failure_id=f"fail:{result.verification_id}",
            failure_type=failure_type,
            verification_id=result.verification_id,
            claim_id=result.claim_id,
            claim_type=result.claim_type,
            claim_text=result.claim_text,
            gap_type=result.gap_type,
            reason_code=reason_code,
            source=source,
            severity=result.severity if result.severity is not None else SeverityBand.MEDIUM,
            severity_score=result.severity_score,
            confidence=result.confidence,
            summary=summary,
            evidence=list(result.evidence),
            grouping_key=result.grouping_key,
            affected_count_hint=affected,
        )

    def classify_all(self, results: Iterable[VerificationResult]) -> list[ClassifiedFailure]:
        classified: list[ClassifiedFailure] = []
        for result in results:
            item = self.classify(result)
            if item is not None:
                classified.append(item)
        return classified

    def classify_report(self, report) -> list[ClassifiedFailure]:
        return self.classify_all(getattr(report, "results", []) or [])
