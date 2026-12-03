"""Root cause description templates (deterministic)."""

from __future__ import annotations

from backend.clustering.models import FailureCluster
from backend.evidence_builder.models import EvidencePacket
from backend.failure_intelligence.models import ClassifiedFailure

DESCRIPTIONS: dict[str, str] = {
    "STALE_POLICY": "Refund service cache still references {old} while {new} is active.",
    "MISSING_ARTIFACT": "Operation generated a confirmation but no underlying artifact was persisted.",
    "WRONG_FILE": "Agent targeted the wrong file: claimed {claimed}, but {actual} changed.",
    "MISSING_CODE_CHANGE": "Claimed fix has no corresponding code change in the repository.",
    "AMOUNT_MISMATCH": "Refund amount in reality does not match the claimed amount.",
    "NOTIFICATION_NOT_FOUND": "Notification was claimed but no delivery record exists.",
    "DELIVERY_STATUS_IGNORED": "Delivery confirmation was ignored while the notification was marked successful.",
}


def build_description(cluster: FailureCluster, failure: ClassifiedFailure | None, packet: EvidencePacket | None) -> str:
    reason = cluster.reason_code or (failure.reason_code if failure else None)
    DESCRIPTIONS.get(reason or "", "{type} failure in {source}.")

    old = "v3"
    new = "v4"
    claimed = "claimed file"
    actual = "actual file"
    if packet is not None:
        if packet.diff.expected is not None:
            claimed = str(packet.diff.expected)
        if packet.diff.actual is not None:
            actual = str(packet.diff.actual)
        if isinstance(packet.diff.expected, str) and packet.diff.expected.startswith("v"):
            old = packet.diff.expected
        if isinstance(packet.diff.actual, str) and packet.diff.actual.startswith("v"):
            new = packet.diff.actual

    # Policy version fallback from check details.
    if packet is not None and isinstance(packet.artifact.details, dict):
        details = packet.artifact.details
        if "claimed_version" in details:
            old = str(details.get("claimed_version"))
        if "active_version" in details:
            new = str(details.get("active_version"))
        if "policy_version" in details and new == "v4":
            new = str(details.get("policy_version"))

    if reason == "STALE_POLICY":
        return f"Refund service cache still references {old} while {new} is active."
    if reason == "WRONG_FILE":
        return f"Agent targeted the wrong file: claimed {claimed}, but {actual} changed."
    if reason == "MISSING_ARTIFACT":
        return "Operation generated a confirmation but no underlying artifact was persisted."
    if reason == "MISSING_CODE_CHANGE":
        return "Claimed fix has no corresponding code change in the repository."
    if reason == "AMOUNT_MISMATCH":
        return "Refund amount in reality does not match the claimed amount."
    if reason == "NOTIFICATION_NOT_FOUND":
        return "Notification was claimed but no delivery record exists."
    if reason == "DELIVERY_STATUS_IGNORED":
        return "Delivery confirmation was ignored while the notification was marked successful."
    if reason == "NOTIFICATION_PENDING":
        return "Notification is still pending but was reported as delivered."
    return f"{cluster.failure_type.value.replace('_', ' ').title()} failure in {cluster.source or 'unknown source'}."
