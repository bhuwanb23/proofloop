"""Fix recommendation engine (Stage 5.2)."""

from __future__ import annotations

import hashlib

from backend.clustering.models import FailureCluster
from backend.evidence_builder.models import EvidencePacket
from backend.fix_engine.catalog import PRIORITY_BY_SEVERITY, TEMPLATES
from backend.fix_engine.location import discover_location
from backend.fix_engine.models import AlternativeFix, FixLocation, FixRecommendation
from backend.fix_engine.patch import PATCH_LABEL, build_patch
from backend.fix_engine.ranking import rank_alternatives
from backend.fix_engine.strategy import select_strategy
from backend.fix_engine.verification import build_verification_steps
from backend.root_cause.models import RootCauseReport


def _priority(cluster: FailureCluster) -> str:
    return PRIORITY_BY_SEVERITY.get(cluster.severity, "MEDIUM")


def _confidence_band(confidence: float) -> str:
    if confidence >= 0.90:
        return "High"
    if confidence >= 0.70:
        return "Medium"
    return "Low"


class FixRecommendationEngine:
    def generate(
        self,
        cluster: FailureCluster,
        root_cause: RootCauseReport,
        evidence: EvidencePacket | None = None,
    ) -> FixRecommendation:
        reason = cluster.reason_code
        template = TEMPLATES.get(reason or "", {
            "title": f"Address {cluster.name}",
            "location": "src/",
            "patch": "- # current\n+ # fixed",
            "verification": ["Re-run verification and confirm failure count drops."],
            "alternatives": [],
            "goal": "Resolve the identified root cause.",
        })

        title = template["title"]
        location, location_confidence = discover_location(reason)
        if location == "unknown":
            location = template.get("location", "src/")
        patch = build_patch(template["patch"])
        steps = build_verification_steps(reason)
        goal = template["goal"]
        strategy = select_strategy(root_cause)

        alts = rank_alternatives([
            AlternativeFix(title=t, location=loc, confidence=conf)
            for (t, loc, conf) in template.get("alternatives", [])
        ])
        locations = [
            FixLocation(location=loc, confidence=conf, reason=reason)
            for (loc, conf, reason) in template.get("locations", [(location, 0.90, "Primary candidate location.")])
        ]
        locations.sort(key=lambda item: -item.confidence)
        implementation_risk, blast_radius, estimated_effort = template.get(
            "risk", ("Medium", "Limited", "30 minutes")
        )

        observed = ""
        if evidence is not None:
            observed = evidence.summary
        prompt = (
            f"Problem:\n{cluster.name}\n\n"
            f"Root Cause:\n{root_cause.description}\n\n"
            f"Observed Evidence:\n{observed or 'n/a'}\n\n"
            f"Goal:\n{goal}\n\n"
            f"Constraints:\n"
            f"Do not change unrelated behavior.\n"
            f"Maintain backward compatibility.\n"
            f"Add regression test.\n"
        )

        confidence = root_cause.confidence
        definitive = confidence >= 0.70
        label = "Recommended Fix" if definitive else "Possible Fix"

        rec_id = "fix_" + hashlib.sha1(cluster.cluster_id.encode()).hexdigest()[:12]

        return FixRecommendation(
            recommendation_id=rec_id,
            cluster_id=cluster.cluster_id,
            priority=_priority(cluster),
            strategy=strategy,
            title=title,
            root_cause=root_cause.description,
            location=location,
            location_confidence=location_confidence,
            confidence=confidence,
            confidence_band=_confidence_band(confidence),
            definitive=definitive,
            label=label,
            prompt=prompt,
            patch_preview=patch,
            patch_label=PATCH_LABEL,
            verification_steps=steps,
            alternatives=alts,
            locations=locations,
            implementation_risk=implementation_risk,
            blast_radius=blast_radius,
            estimated_effort=estimated_effort,
        )
