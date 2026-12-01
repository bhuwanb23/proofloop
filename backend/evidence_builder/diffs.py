"""Diff generation for evidence packets."""

from __future__ import annotations

from typing import Any

from backend.evidence_builder.models import DiffEvidence


def _check_evidence(check: dict) -> dict:
    if not isinstance(check, dict):
        return {}
    ev = check.get("evidence", {})
    return ev if isinstance(ev, dict) else {}


def generate_diff(gap_type: str | None, reason_code: str | None, check: dict) -> DiffEvidence:
    ev = _check_evidence(check)
    gap = (gap_type or "").lower()

    if gap == "missingartifact" or reason_code in {"MISSING_ARTIFACT", "MISSING_CODE_CHANGE", "MISSING_POLICY", "COMMIT_NOT_FOUND", "FILE_NOT_CREATED", "FILE_NOT_DELETED", "NO_CHANGE", "NOTIFICATION_NOT_FOUND"}:
        expected = _expected_for_reason(reason_code, ev)
        return DiffEvidence(diff_type="missing", expected=expected, actual=None, difference="Expected artifact not found in reality.")

    if gap == "staleartifact" or reason_code in {"STALE_POLICY", "STALE_ARTIFACT"}:
        claimed = ev.get("claimed_version") or ev.get("claim_version")
        active = ev.get("active_version") or ev.get("policy_version")
        # Fallback: search nested.
        if claimed is None:
            claimed = ev.get("claimed_rule_value")
        if active is None:
            active = ev.get("active_rule_value")
        return DiffEvidence(diff_type="version", expected=claimed, actual=active, difference="Claim built on an outdated version of reality.")

    if gap == "wrongartifact" or reason_code in {"WRONG_FILE", "AMOUNT_MISMATCH", "CUSTOMER_MISMATCH", "CURRENCY_MISMATCH", "PAYMENT_MISMATCH", "WRONG_ARTIFACT"}:
        # Value diff for amounts.
        if reason_code == "AMOUNT_MISMATCH":
            fin = ev.get("financial", {}) if isinstance(ev.get("financial"), dict) else {}
            actual_amount = fin.get("amount")
            # claimed amount not stored in connector evidence; use reason text fallback.
            return DiffEvidence(diff_type="value", expected="claimed amount", actual=actual_amount, difference="Claimed amount does not match actual amount.")
        if reason_code == "WRONG_FILE":
            claimed_file = ev.get("claimed_file") or ev.get("claimed_files")
            changed = ev.get("changed_files")
            return DiffEvidence(diff_type="file", expected=claimed_file, actual=changed, difference="Claimed file does not match changed file.")
        if reason_code in {"CUSTOMER_MISMATCH"}:
            return DiffEvidence(diff_type="value", expected=ev.get("claimed_customer"), actual=ev.get("actual_customer"), difference="Customer mismatch.")
        return DiffEvidence(diff_type="value", expected="claimed artifact", actual="different artifact", difference="Artifact does not match claim.")

    if gap == "partialcompletion":
        return DiffEvidence(diff_type="partial", expected="full completion", actual="partial completion", difference="Only part of the claim is supported by reality.")

    if gap == "policymismatch":
        return DiffEvidence(diff_type="policy", expected=ev.get("claimed_decision"), actual=ev.get("expected_decision"), difference="Claim conflicts with active policy.")

    if gap == "statedrift":
        return DiffEvidence(diff_type="state", expected="claimed change present", actual="change reverted", difference="Reality moved after the claim.")

    return DiffEvidence(diff_type="generic", expected=None, actual=None, difference="Mismatch between claim and reality.")


def _expected_for_reason(reason_code: str | None, ev: dict) -> Any:
    if reason_code == "MISSING_ARTIFACT":
        return "refund object" if "refund" in str(ev).lower() else "artifact"
    if reason_code == "MISSING_CODE_CHANGE":
        return "code change"
    if reason_code == "MISSING_POLICY":
        return "policy document"
    if reason_code == "COMMIT_NOT_FOUND":
        return ev.get("claimed_commit")
    if reason_code == "FILE_NOT_CREATED":
        return ev.get("claimed_file") or ev.get("claimed_files")
    if reason_code == "FILE_NOT_DELETED":
        return ev.get("claimed_file") or ev.get("claimed_files")
    if reason_code == "NO_CHANGE":
        return ev.get("claimed_file") or ev.get("claimed_files")
    if reason_code == "NOTIFICATION_NOT_FOUND":
        return ev.get("recipient")
    return None
