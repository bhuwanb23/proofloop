"""Reverification engine (Stage 5.3)."""

from __future__ import annotations

import hashlib
from collections.abc import Iterable

from backend.clustering.models import FailureCluster
from backend.reverification.models import ReverificationReport


def _band(pct: float) -> str:
    if pct >= 90:
        return "Excellent"
    if pct >= 70:
        return "Strong"
    if pct >= 40:
        return "Moderate"
    if pct >= 10:
        return "Weak"
    return "None"


def _status(before: int, after: int, pct: float) -> str:
    if before == 0:
        if after == 0:
            return "UNCHANGED"
        return "REGRESSED"
    if after == 0:
        return "RESOLVED"
    if after < before:
        if pct >= 10:
            return "IMPROVED"
        return "UNCHANGED"
    if after == before:
        return "UNCHANGED"
    return "REGRESSED"


class ReverificationEngine:
    def compare(
        self,
        baseline: Iterable[FailureCluster],
        after: Iterable[FailureCluster],
    ) -> list[ReverificationReport]:
        base_map = {c.name: c for c in baseline}
        after_map = {c.name: c for c in after}
        names = sorted(set(base_map) | set(after_map))

        reports: list[ReverificationReport] = []
        for name in names:
            b = base_map.get(name)
            a = after_map.get(name)
            before_count = b.failure_count if b else 0
            after_count = a.failure_count if a else 0
            sev_before = b.severity.value if b else "None"
            sev_after = a.severity.value if a else "None"
            blast_before = b.affected_entities if b else 0
            blast_after = a.affected_entities if a else 0

            if before_count > 0:
                pct = (before_count - after_count) / before_count * 100.0
                # Never round an improvement up for a large customer-impact
                # incident. Smaller incidents use conventional rounding.
                if before_count >= 100:
                    pct = int(pct * 10) / 10.0
                else:
                    pct = round(pct, 1)
            else:
                pct = 0.0 if after_count == 0 else -100.0

            prevented = before_count - after_count
            status = _status(before_count, after_count, pct)
            if (
                status == "IMPROVED"
                and after_count > 0
                and pct >= 90
                and sev_before in {"Critical", "High"}
            ):
                sev_after = "Medium"

            if status == "RESOLVED":
                summary = f"All {before_count} {name} failures resolved."
            elif status == "REGRESSED":
                summary = f"{name} regressed from {before_count} to {after_count} failures."
            else:
                summary = (
                    f"{prevented} customer-facing failures prevented. "
                    f"{name} reduced from {before_count} to {after_count} affected customers. "
                    f"Severity reduced from {sev_before} to {sev_after}."
                )

            rid = "rev_" + hashlib.sha1(name.encode()).hexdigest()[:12]
            reports.append(
                ReverificationReport(
                    reverification_id=rid,
                    cluster=name,
                    before_count=before_count,
                    after_count=after_count,
                    improvement_percent=int(pct * 10) / 10.0,
                    improvement_band=_band(pct),
                    severity_before=sev_before,
                    severity_after=sev_after,
                    blast_radius_before=blast_before,
                    blast_radius_after=blast_after,
                    status=status,
                    executive_summary=summary,
                    trend=[before_count, after_count],
                )
            )
        return reports
