"""Evidence builder (Stage 4.4)."""

from __future__ import annotations

import hashlib
from typing import Any

from backend.clustering.models import FailureCluster
from backend.evidence_builder.diffs import generate_diff
from backend.evidence_builder.models import (
    ArtifactEvidence,
    ClaimEvidence,
    EvidenceLevels,
    EvidencePacket,
)
from backend.failure_intelligence.models import ClassifiedFailure
from backend.verification.models import VerificationResult


class EvidenceBuilder:
    """Builds an evidence packet for a failure cluster."""

    def build(
        self,
        cluster: FailureCluster,
        failures: list[ClassifiedFailure],
        verification_results: dict[str, VerificationResult] | None = None,
    ) -> EvidencePacket:
        verification_results = verification_results or {}
        failure_map = {f.failure_id: f for f in failures}
        members = [failure_map[fid] for fid in cluster.member_failure_ids if fid in failure_map]
        if not members:
            members = [f for f in failures if f.grouping_key == cluster.grouping_key]
        representative = members[0] if members else None

        verification_result = None
        if representative is not None:
            verification_result = verification_results.get(representative.verification_id)

        claim_statement = ""
        if representative is not None:
            claim_statement = representative.claim_text
        if not claim_statement and verification_result is not None:
            claim_statement = verification_result.claim_text

        # Governing check.
        check: dict[str, Any] = {}
        if verification_result is not None and verification_result.checks:
            for c in verification_result.checks:
                if c.verdict == (verification_result.status.value if hasattr(verification_result.status, "value") else str(verification_result.status)):
                    check = c.model_dump() if hasattr(c, "model_dump") else dict(c)
                    break
            if not check:
                first = verification_result.checks[0]
                check = first.model_dump() if hasattr(first, "model_dump") else dict(first)

        artifact_type = check.get("source", cluster.source or "unknown")
        artifact_status = check.get("verdict", "unknown")
        artifact_details = dict(check.get("evidence", {}) or {})
        artifact = ArtifactEvidence(
            artifact_type=artifact_type,
            status=str(artifact_status).lower(),
            details=artifact_details,
        )

        gap_type = representative.gap_type if representative is not None else None
        reason_code = representative.reason_code if representative is not None else cluster.reason_code
        diff = generate_diff(gap_type, reason_code, check)

        # Confidence: min across members or representative.
        if members:
            confidence = min((m.confidence for m in members), default=0.0)
        elif representative is not None:
            confidence = representative.confidence
        else:
            confidence = 0.0
        if verification_result is not None:
            confidence = min(confidence, verification_result.confidence) if confidence else verification_result.confidence

        summary = (
            f"{cluster.name} detected. {cluster.affected_entities} affected. "
            f"Severity: {cluster.severity.value}. Root cause: {cluster.root_cause}."
        )

        executive = f"{cluster.name} detected. {cluster.affected_entities} affected. Severity: {cluster.severity.value}."
        engineer = (
            f"Claim: {claim_statement or 'n/a'}. "
            f"Artifact: {artifact.artifact_type} ({artifact.status}). "
            f"Diff: {diff.difference}"
        )
        raw = f"cluster_id={cluster.cluster_id}; diff_type={diff.diff_type}; expected={diff.expected}; actual={diff.actual}"

        evidence_id = "ev_" + hashlib.sha1(cluster.cluster_id.encode()).hexdigest()[:12]

        return EvidencePacket(
            evidence_id=evidence_id,
            cluster_id=cluster.cluster_id,
            claim=ClaimEvidence(statement=claim_statement, source="agent"),
            artifact=artifact,
            diff=diff,
            summary=summary,
            confidence=round(confidence, 2),
            levels=EvidenceLevels(executive=executive, engineer=engineer, raw=raw),
            evidence=list(cluster.member_failure_ids[:0]) + (verification_result.evidence if verification_result is not None else []),
            failure_count=cluster.failure_count,
            affected_entities=cluster.affected_entities,
        )
