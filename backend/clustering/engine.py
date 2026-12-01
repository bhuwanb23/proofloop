"""Failure clustering engine (Stage 4.3)."""

from __future__ import annotations

import hashlib
from collections import defaultdict
from collections.abc import Iterable

from backend.clustering.models import FailureCluster
from backend.clustering.patterns import pattern_name, root_cause
from backend.core.severity import SeverityBand
from backend.failure_intelligence.models import ClassifiedFailure


def _cluster_key(failure: ClassifiedFailure) -> str:
    if failure.grouping_key:
        return failure.grouping_key
    return f"{failure.failure_type.value}:{failure.source}:{failure.reason_code}"


class FailureClusterer:
    """Deterministic rule-based clustering of classified failures."""

    def cluster(
        self,
        failures: Iterable[ClassifiedFailure],
        affected_counts: dict[str, int] | None = None,
    ) -> list[FailureCluster]:
        groups: dict[str, list[ClassifiedFailure]] = defaultdict(list)
        for failure in failures:
            groups[_cluster_key(failure)].append(failure)

        clusters: list[FailureCluster] = []
        for key, members in groups.items():
            representative = members[0]
            name = pattern_name(representative)
            cause = root_cause(representative)
            count = len(members)
            affected = 0
            for member in members:
                hint = member.affected_count_hint
                affected += hint if (hint is not None and hint > 0) else 1
            if affected_counts:
                affected = affected_counts.get(key, affected)

            # Severity: max score among members.
            top = max(members, key=lambda m: m.severity_score)
            severity = top.severity if top.severity is not None else SeverityBand.LOW
            score = top.severity_score

            cluster_id = "cluster_" + hashlib.sha1(key.encode()).hexdigest()[:12]

            clusters.append(
                FailureCluster(
                    cluster_id=cluster_id,
                    name=name,
                    failure_type=representative.failure_type,
                    source=representative.source,
                    reason_code=representative.reason_code,
                    grouping_key=key,
                    failure_count=count,
                    severity=severity,
                    severity_score=score,
                    affected_entities=affected,
                    root_cause=cause,
                    first_seen=None,
                    last_seen=None,
                    examples=[m.failure_id for m in members[:5]],
                    member_failure_ids=[m.failure_id for m in members],
                )
            )

        # Sort by severity score desc, then name for determinism.
        clusters.sort(key=lambda c: (-c.severity_score, c.name, c.cluster_id))
        return clusters
