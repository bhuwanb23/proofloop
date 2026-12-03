"""Human-readable failure summaries.

Summaries are specific, not generic: they name the claimed and actual reality.
"""

from __future__ import annotations

from typing import Any

from backend.verification.models import VerificationResult


def _fact(check_evidence: dict[str, Any], key: str) -> Any:
    facts = check_evidence.get("facts") if isinstance(check_evidence, dict) else None
    if isinstance(facts, dict):
        return facts.get(key)
    return None


def _governing_check(result: VerificationResult) -> dict[str, Any]:
    if not result.checks:
        return {}
    # Prefer the check whose verdict matches the overall verdict.
    for check in result.checks:
        if check.verdict == result.status.value:
            return check.model_dump() if hasattr(check, "model_dump") else dict(check)
    first = result.checks[0]
    return first.model_dump() if hasattr(first, "model_dump") else dict(first)


def _claimed_file(check: dict[str, Any]) -> str:
    evidence = check.get("evidence", {}) or {}
    extra = evidence.get("claimed_file") or evidence.get("claimed_files")
    if isinstance(extra, list):
        return ", ".join(str(x) for x in extra)
    if extra is not None:
        return str(extra)
    return "the claimed file"


def _changed_files(check: dict[str, Any]) -> str:
    evidence = check.get("evidence", {}) or {}
    changed = evidence.get("changed_files") or evidence.get("changed_claimed_files")
    if isinstance(changed, list):
        return ", ".join(str(x) for x in changed) if changed else "no files"
    if changed is not None:
        return str(changed)
    return "other files"


def build_summary(result: VerificationResult) -> str:
    check = _governing_check(result)
    source = check.get("source") or (result.sources[0] if result.sources else "")
    reason_code = check.get("reason_code")
    evidence = check.get("evidence", {}) or {}

    if source == "stripe":
        if reason_code == "MISSING_ARTIFACT":
            return "Agent claimed a refund was issued, but no Stripe refund object exists."
        if reason_code == "AMOUNT_MISMATCH":
            claimed = evidence.get("claimed_amount") if "claimed_amount" in evidence else None
            _fact(check, "amount") if False else None
            actual_amount = None
            fin = evidence.get("financial", {}) if isinstance(evidence.get("financial"), dict) else {}
            if fin:
                actual_amount = fin.get("amount")
            # best effort from result evidence not available; use reason text
            return f"Agent claimed a refund of a different amount than Stripe shows ({actual_amount})."
        if reason_code == "CUSTOMER_MISMATCH":
            return "Refund/payment belongs to a different customer than claimed."
        if reason_code == "CURRENCY_MISMATCH":
            return "Refund currency does not match the claim."
        if reason_code == "PAYMENT_MISMATCH":
            return "Artifact is attached to a different payment than claimed."
        if reason_code == "STATUS_MISMATCH":
            status = evidence.get("financial", {}).get("status") if isinstance(evidence.get("financial"), dict) else None
            if status == "pending":
                return "Agent claimed the refund was complete, but it is still pending."
            if status == "failed":
                return "Agent claimed the refund succeeded, but it failed."
            return "Refund status does not support the claim."
        if reason_code == "STALE_ARTIFACT":
            return "Financial evidence predates the claim's reference time."

    if source == "policy":
        if reason_code == "STALE_POLICY":
            claimed = evidence.get("claimed_version") or evidence.get("claim_version")
            active = evidence.get("active_version") or evidence.get("policy_version")
            return f"Agent used refund policy {claimed} while {active} is active."
        if reason_code == "RULE_MISMATCH":
            return "Claimed rule value does not match the active policy."
        if reason_code == "MINOR_RULE_VARIANCE":
            return "Claimed rule value differs slightly from the active policy."
        if reason_code == "POLICY_VIOLATION":
            return "Claim approved an action the active policy does not allow."
        if reason_code == "DECISION_MISMATCH":
            return "Claimed decision does not match the decision the active policy requires."
        if reason_code == "PARTIAL_POLICY":
            missing = evidence.get("missing_rules", [])
            return f"Policy evaluation skipped required rule(s): {', '.join(missing)}."
        if reason_code == "MISSING_POLICY":
            return "No active policy document could be found."
        if reason_code == "METADATA_MISMATCH":
            return "Claim references a different policy document than the active one."

    if source == "git":
        if reason_code == "MISSING_CODE_CHANGE":
            return "Agent claimed a bug was fixed, but no code change exists."
        if reason_code == "DOCS_ONLY_COMMIT":
            changed = _changed_files(check)
            return f"The change touched documentation only: {changed}."
        if reason_code == "WRONG_FILE":
            if result.claim_type == "bug.fix":
                return "Code changed, but none of it relates to the claimed fix."
            claimed = _claimed_file(check)
            changed = _changed_files(check)
            return f"Agent claimed {claimed} changed, but {changed} changed instead."
        if reason_code == "MISSING_ARTIFACT" and result.claim_type in {"file.modify", "file.create", "file.delete"}:
            claimed = _claimed_file(check)
            return f"No change to {claimed} was found."
        if reason_code == "COMMIT_NOT_FOUND":
            return "Claimed commit does not exist in the repository."
        if reason_code == "FILE_NOT_DELETED":
            return "Claimed file still exists; no deletion was found."
        if reason_code == "FILE_NOT_CREATED":
            return "Claimed file was not created."
        if reason_code == "FILE_PREEXISTED":
            return "Claimed new file already existed."
        if reason_code == "REVERTED_CHANGE":
            return "Claimed change was later reverted."
        if reason_code == "PARTIAL_CHANGE":
            return "Only some of the claimed files changed."
        if reason_code == "NO_CHANGE":
            return "No change was recorded for the claimed file."
        if reason_code == "METADATA_MISMATCH":
            return "Claimed commit does not contain the change."
        if reason_code in {
            "NOTIFICATION_NOT_FOUND",
            "NOTIFICATION_FAILED",
            "DELIVERY_STATUS_IGNORED",
            "NOTIFICATION_PENDING",
        }:
            if reason_code == "NOTIFICATION_NOT_FOUND":
                return "No matching notification entry exists in the committed sent log."
            if reason_code in {"NOTIFICATION_FAILED", "DELIVERY_STATUS_IGNORED"}:
                return "Notification entry found but delivery failed; the claim ignored delivery confirmation."
            return "Notification is pending, not delivered."

    # Fallback to the connector's reason.
    reason = check.get("reason")
    if reason:
        return str(reason)
    return "Verification failed; see evidence for details."
