"""Fix recommendation engine (Stage 5.2)."""

from __future__ import annotations

import hashlib

from backend.clustering.models import FailureCluster
from backend.evidence_builder.models import EvidencePacket
from backend.fix_engine.catalog import PRIORITY_BY_SEVERITY, TEMPLATES
from backend.fix_engine.models import AlternativeFix, FixRecommendation
from backend.root_cause.models import RootCauseReport


def _priority(cluster: FailureCluster) -> str:
    return PRIORITY_BY_SEVERITY.get(cluster.severity, "MEDIUM")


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
        location = template["location"]
        patch = template["patch"]
        steps = list(template["verification"])
        goal = template["goal"]
        alts = [
            AlternativeFix(title=t, location=loc, confidence=conf)
            for (t, loc, conf) in template.get("alternatives", [])
        ]

        # Prompt generation.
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

        rec_id = "fix_" + hashlib.sha1(cluster.cluster_id.encode()).hexdigest()[:12]

        return FixRecommendation(
            recommendation_id=rec_id,
            cluster_id=cluster.cluster_id,
            priority=_priority(cluster),
            title=title,
            root_cause=root_cause.description,
            location=location,
            confidence=root_cause.confidence,
            prompt=prompt,
            patch_preview=patch,
            verification_steps=steps,
            alternatives=alts,
        )
