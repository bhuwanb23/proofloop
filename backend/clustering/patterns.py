"""Pattern naming and root-cause aggregation for Stage 4.3."""

from __future__ import annotations

from backend.core.taxonomy import FailureType
from backend.failure_intelligence.models import ClassifiedFailure

PATTERN_NAMES: dict[str, str] = {
    "STALE_POLICY": "Policy Drift",
    "MISSING_ARTIFACT:stripe": "Missing Refund Artifacts",
    "AMOUNT_MISMATCH": "Wrong Refund Amounts",
    "CUSTOMER_MISMATCH": "Wrong Customer Refunds",
    "STATUS_MISMATCH": "Incomplete Refunds",
    "MISSING_CODE_CHANGE": "Missing Code Changes",
    "WRONG_FILE": "Wrong File Updates",
    "DOCS_ONLY_COMMIT": "Documentation-Only Changes",
    "COMMIT_NOT_FOUND": "Missing Commits",
    "NOTIFICATION_NOT_FOUND": "Missing Notifications",
    "NOTIFICATION_FAILED": "Failed Notifications",
    "DELIVERY_STATUS_IGNORED": "Email Delivery Mismatches",
    "NOTIFICATION_PENDING": "Pending Notifications",
    "MISSING_POLICY": "Missing Policies",
    "RULE_MISMATCH": "Policy Rule Mismatches",
    "POLICY_VIOLATION": "Policy Violations",
    "DECISION_MISMATCH": "Policy Decision Mismatches",
    "PARTIAL_POLICY": "Incomplete Policy Checks",
    "METADATA_MISMATCH": "Metadata Mismatches",
    "REVERTED_CHANGE": "Reverted Changes",
    "PARTIAL_CHANGE": "Partial Changes",
    "FILE_NOT_CREATED": "Missing File Creations",
    "FILE_NOT_DELETED": "Missing File Deletions",
    "FILE_PREEXISTED": "Pre-existing Files",
    "NO_CHANGE": "No Code Changes",
    "AMBIGUOUS_FIX": "Ambiguous Fixes",
}

ROOT_CAUSES: dict[str, str] = {
    "STALE_POLICY": "Service still using an outdated policy version.",
    "MISSING_ARTIFACT:stripe": "Refund service not issuing refunds.",
    "AMOUNT_MISMATCH": "Refund amounts do not match claims.",
    "MISSING_CODE_CHANGE": "Claimed fix has no corresponding code change.",
    "WRONG_FILE": "Changes target the wrong file.",
    "MISSING_POLICY": "No active policy document found.",
    "NOTIFICATION_NOT_FOUND": "Notification never delivered.",
    "DELIVERY_STATUS_IGNORED": "Delivery confirmation ignored.",
}


def pattern_name(failure: ClassifiedFailure) -> str:
    if failure.reason_code in PATTERN_NAMES:
        return PATTERN_NAMES[failure.reason_code]
    key = f"{failure.reason_code}:{failure.source}"
    if key in PATTERN_NAMES:
        return PATTERN_NAMES[key]
    # Fallback by failure type.
    fallback = {
        FailureType.MISSING_ARTIFACT: "Missing Artifacts",
        FailureType.WRONG_ARTIFACT: "Wrong Artifacts",
        FailureType.PARTIAL_COMPLETION: "Partial Completions",
        FailureType.POLICY_MISMATCH: "Policy Mismatches",
        FailureType.STATE_DRIFT: "State Drift",
        FailureType.STALE_ARTIFACT: "Stale Artifacts",
    }
    return fallback.get(failure.failure_type, "Unknown Failure Pattern")


def root_cause(failure: ClassifiedFailure) -> str:
    if failure.reason_code in ROOT_CAUSES:
        return ROOT_CAUSES[failure.reason_code]
    key = f"{failure.reason_code}:{failure.source}"
    if key in ROOT_CAUSES:
        return ROOT_CAUSES[key]
    return f"{failure.failure_type.value.replace('_', ' ').title()} in {failure.source or 'unknown source'}."
