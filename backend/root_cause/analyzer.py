"""Pattern analyzer for root cause generation (Stage 5.1)."""

from __future__ import annotations

from backend.clustering.models import FailureCluster
from backend.evidence_builder.models import EvidencePacket


def analyze_pattern(cluster: FailureCluster, evidence: EvidencePacket | None) -> dict[str, object]:
    signals: dict[str, object] = {
        "failure_count": cluster.failure_count,
        "affected_entities": cluster.affected_entities,
        "reason_code": cluster.reason_code,
        "failure_type": cluster.failure_type.value,
        "source": cluster.source,
        "shared_reason": True,
        "version_drift": False,
    }
    if evidence is not None:
        if evidence.diff.diff_type == "version":
            signals["version_drift"] = True
        if evidence.diff.expected is not None and evidence.diff.actual is not None:
            signals["claim_vs_reality"] = {
                "expected": evidence.diff.expected,
                "actual": evidence.diff.actual,
            }
    return signals
