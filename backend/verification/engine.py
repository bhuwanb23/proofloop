"""Verification engine — the product.

Compares structured claims against the reality returned by connectors and
produces deterministic PASS / FAIL / PARTIAL / STALE verdicts with evidence,
severity, reason, confidence and a grouping key for Stage 4.
"""

from __future__ import annotations

from typing import Any

from backend.claim_intelligence.schema import StructuredClaim
from backend.connectors.base import ArtifactConnector
from backend.connectors.registry import ConnectorRegistry, default_registry
from backend.core.severity import SeverityBand
from backend.verification.confidence import aggregate_confidence, confidence_level
from backend.verification.evidence import build_evidence
from backend.verification.gaps import gap_label_from_failure
from backend.verification.models import (
    CheckOutcome,
    SeverityAssessment,
    UnverifiableClaim,
    VerificationMetrics,
    VerificationReport,
    VerificationResult,
    VerificationState,
)
from backend.verification.rules import rules_for, triggered_rules
from backend.verification.scoring import (
    VERDICT_RANK,
    partial_ratio_from_evidence,
    score_for_verdict,
)
from backend.verification.severity import assess_severity

VERDICT_FROM_CONNECTOR = {
    "VERIFIED": VerificationState.PASS,
    "FAILED": VerificationState.FAIL,
    "PARTIAL": VerificationState.PARTIAL,
    "STALE": VerificationState.STALE,
}


class VerificationEngine:
    """Deterministic claim-vs-reality comparison engine."""

    def __init__(self, registry: ConnectorRegistry | None = None) -> None:
        self.registry = registry or default_registry()

    def connectors_for(self, claim: StructuredClaim) -> list[ArtifactConnector]:
        return self.registry.for_claim(claim)

    def run_checks(self, claim: StructuredClaim) -> list[CheckOutcome]:
        outcomes: list[CheckOutcome] = []
        for connector in self.connectors_for(claim):
            result = connector.run(claim)
            verdict = VERDICT_FROM_CONNECTOR.get(str(result.status.value), None)
            gap = None
            if verdict is not None:
                gap = gap_label_from_failure(result.failure_type).value if result.failure_type else "None"
                if verdict == VerificationState.PASS:
                    gap = "None"
            gap_label = gap if gap is not None else None
            # For unknown connector results there is no verdict.
            if verdict is None:
                outcomes.append(
                    CheckOutcome(
                        source=connector.source,
                        connector=connector.__class__.__name__,
                        verdict="UNKNOWN",
                        gap_type=None,
                        reason_code=result.reason_code,
                        severity=result.severity,
                        severity_score=0,
                        score=0.0,
                        confidence=result.confidence,
                        artifact_id=result.artifact_id,
                        reason=result.reason,
                        evidence=dict(result.evidence),
                    )
                )
                continue
            assessment = assess_severity(
                source=connector.source,
                reason_code=result.reason_code,
                verdict=verdict.value,
                claim_type=claim.claim_type,
                category=claim.category.value if hasattr(claim.category, "value") else str(claim.category),
                gap=gap_label or "None",
            )
            outcomes.append(
                CheckOutcome(
                    source=connector.source,
                    connector=connector.__class__.__name__,
                    verdict=verdict.value,
                    gap_type=gap_label,
                    reason_code=result.reason_code,
                    severity=assessment.band,
                    severity_score=assessment.score,
                    score=score_for_verdict(verdict),
                    confidence=result.confidence,
                    artifact_id=result.artifact_id,
                    reason=result.reason,
                    evidence=dict(result.evidence),
                )
            )
        return outcomes

    def verify(self, claim: StructuredClaim) -> VerificationResult | UnverifiableClaim:
        outcomes = self.run_checks(claim)
        verdict_outcomes = [outcome for outcome in outcomes if outcome.verdict != "UNKNOWN"]
        if not verdict_outcomes:
            return UnverifiableClaim(
                claim_id=claim.claim_id,
                claim_type=claim.claim_type,
                claim_text=claim.text,
                category=claim.category.value if hasattr(claim.category, "value") else str(claim.category),
                reason="; ".join(outcome.reason for outcome in outcomes) if outcomes else "No connector supports this claim.",
                sources=[outcome.source for outcome in outcomes],
                checks=outcomes,
            )

        # Govern by worst verdict, then highest severity, then source order.
        governing = min(
            verdict_outcomes,
            key=lambda outcome: (-VERDICT_RANK.get(VerificationState(outcome.verdict), 0), -outcome.severity_score, outcomes.index(outcome)),
        )
        # min with negative keys gives worst; but tie-break by source order needs stable ordering.
        # Recompute deterministically:
        ranked = sorted(
            verdict_outcomes,
            key=lambda outcome: (
                -VERDICT_RANK.get(VerificationState(outcome.verdict), 0),
                -outcome.severity_score,
                outcomes.index(outcome),
            ),
        )
        governing = ranked[0]

        verdict = VerificationState(governing.verdict)
        gap = governing.gap_type if governing.gap_type not in (None, "None") else None
        # For PASS ensure gap None.
        if verdict == VerificationState.PASS:
            gap = None

        category = claim.category.value if hasattr(claim.category, "value") else str(claim.category)
        severity = assess_severity(
            source=governing.source,
            reason_code=governing.reason_code,
            verdict=verdict.value,
            claim_type=claim.claim_type,
            category=category,
            gap=gap or "None",
        )
        # Use the highest severity across checks for the overall assessment.
        highest = max(verdict_outcomes, key=lambda o: o.severity_score)
        if highest.severity_score > severity.score and verdict != VerificationState.PASS:
            severity = assess_severity(
                source=highest.source,
                reason_code=highest.reason_code,
                verdict=verdict.value,
                claim_type=claim.claim_type,
                category=category,
                gap=gap or "None",
            )
            # Keep score from highest profile.
            severity = SeverityAssessment(
                score=highest.severity_score,
                band=highest.severity or severity.band,
                impact=severity.impact,
                frequency=severity.frequency,
                blast_radius=severity.blast_radius,
                profile=severity.profile,
            )

        confidence = aggregate_confidence([outcome.confidence for outcome in verdict_outcomes])
        score = score_for_verdict(verdict)
        # Partial with ratio.
        if verdict == VerificationState.PARTIAL:
            ratio = None
            for outcome in verdict_outcomes:
                if outcome.verdict == "PARTIAL":
                    ratio = partial_ratio_from_evidence(outcome.evidence)
                    if ratio is not None:
                        break
            if ratio is not None:
                from backend.verification.scoring import score_for_partial

                score = score_for_partial(ratio)

        artifact_ids = [outcome.artifact_id for outcome in outcomes if outcome.artifact_id]
        primary_artifact = governing.artifact_id

        reason = governing.reason
        if len(verdict_outcomes) > 1:
            reason = f"{governing.source}: {governing.reason}"

        rules = rules_for(claim.claim_type)
        triggered = []
        for outcome in verdict_outcomes:
            triggered.extend(triggered_rules(outcome.source, outcome.reason_code, claim.claim_type))
        triggered = list(dict.fromkeys(triggered))

        gap_value_for_evidence = gap if gap is not None else "None"
        evidence_items = build_evidence(
            claim_id=claim.claim_id,
            claim_type=claim.claim_type,
            claim_text=claim.text,
            asserted_status=claim.status,
            checks=outcomes,
            governing=governing,
            gap=gap_value_for_evidence,
            severity=severity,
            verdict=verdict.value,
        )

        grouping_key = None
        if verdict != VerificationState.PASS:
            grouping_key = f"{governing.source}:{gap or 'None'}:{claim.claim_type}:{governing.reason_code}"

        return VerificationResult(
            verification_id=f"vrf:{claim.claim_id}",
            claim_id=claim.claim_id,
            claim_type=claim.claim_type,
            claim_text=claim.text,
            category=category,
            artifact_id=primary_artifact,
            artifact_ids=artifact_ids,
            status=verdict,
            gap_type=gap,
            severity=severity.band if severity.score > 0 or verdict != VerificationState.PASS else SeverityBand.LOW,
            severity_score=severity.score,
            score=score,
            confidence=confidence,
            confidence_level=confidence_level(confidence),
            reason=reason,
            sources=[outcome.source for outcome in outcomes],
            checks=outcomes,
            rules_applied=rules,
            rules_triggered=triggered,
            evidence=evidence_items,
            grouping_key=grouping_key,
        )

    def verify_all(self, claims: list[StructuredClaim]) -> VerificationReport:
        results: list[VerificationResult] = []
        unverified: list[UnverifiableClaim] = []
        for claim in claims:
            outcome = self.verify(claim)
            if isinstance(outcome, UnverifiableClaim):
                unverified.append(outcome)
            else:
                results.append(outcome)

        passed = sum(1 for r in results if r.status == VerificationState.PASS)
        failed = sum(1 for r in results if r.status == VerificationState.FAIL)
        partial = sum(1 for r in results if r.status == VerificationState.PARTIAL)
        stale = sum(1 for r in results if r.status == VerificationState.STALE)

        by_gap: dict[str, int] = {}
        for r in results:
            if r.gap_type:
                by_gap[r.gap_type] = by_gap.get(r.gap_type, 0) + 1

        impact_score = sum(r.severity_score for r in results if r.status != VerificationState.PASS)

        highest_score = max((r.severity_score for r in results), default=0)
        highest_band = None
        if highest_score > 0:
            from backend.core.severity import severity_band

            highest_band = severity_band(highest_score)

        aggregate_status = None
        if results:
            # Worst verdict wins.
            worst = max(results, key=lambda r: VERDICT_RANK.get(r.status, 0))
            aggregate_status = worst.status

        metrics = VerificationMetrics(
            claims_processed=len(claims),
            verdicts=len(results),
            passed=passed,
            failed=failed,
            partial=partial,
            stale=stale,
            unverified=len(unverified),
            pass_rate=round(passed / len(results), 4) if results else 0.0,
            impact_score=impact_score,
            highest_severity=highest_band,
            highest_severity_score=highest_score,
            by_gap=by_gap,
        )

        grouping_keys = [r.grouping_key for r in results if r.grouping_key]

        return VerificationReport(
            aggregate_status=aggregate_status,
            results=results,
            unverified=unverified,
            metrics=metrics,
            claim_count=len(claims),
            claim_ids=[c.claim_id for c in claims],
            grouping_keys=grouping_keys,
        )

    def verify_trace(
        self, trace: dict[str, Any], actor: str | None = None, run_id: str | None = None
    ) -> VerificationReport:
        from backend.claim_intelligence import ClaimExtractionPipeline

        extraction = ClaimExtractionPipeline().extract(trace, actor=actor, run_id=run_id)
        return self.verify_all(extraction.claims)


