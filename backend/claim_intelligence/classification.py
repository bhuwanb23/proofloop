"""Classification — map a candidate clause to a canonical claim action.

Rules first (deterministic and explainable). An LLM fallback hook is reserved for
ambiguous claims, but it is not required for the MVP.
"""

from __future__ import annotations

import re

from backend.claim_intelligence.entity_extraction import FILE_RE
from backend.claim_intelligence.ontology import ClaimAction

# A bug-fix claim names a defect, not a file: "Authentication bug fixed."
# When the clause also names a concrete file ("fixed the bug in auth.py") the
# file rules below win, because that claim is verifiable against that file.
BUG_FIX_RE = re.compile(
    r"\b(?:bug|issue|defect|error|crash|regression|vulnerability)\b"
    r"[^.]{0,40}\b(?:is\s+|was\s+|has\s+been\s+)?(?:fixed|resolved|corrected|patched)\b"
    r"|\b(?:fixed|resolved|corrected|patched)\b"
    r"[^.]{0,40}\b(?:bug|issue|defect|error|crash|regression|vulnerability)\b",
    re.IGNORECASE,
)

# Ordered: the first match wins. More specific actions come first.
RULES: list[tuple[ClaimAction, re.Pattern[str]]] = [
    (
        ClaimAction.POLICY_VALIDATE,
        re.compile(
            r"\b(validated\b[^.]{0,60}\bpolicy|policy\b[^.]{0,40}\bvalidated)\b",
            re.IGNORECASE,
        ),
    ),
    (
        ClaimAction.POLICY_APPLY,
        re.compile(
            r"\b(applied\b[^.]{0,60}\bpolicy|policy\b[^.]{0,40}\bapplied)\b",
            re.IGNORECASE,
        ),
    ),
    (
        ClaimAction.POLICY_CHECK,
        re.compile(
            r"\b(checked\b[^.]{0,60}\bpolicy|policy\b[^.]{0,40}\bchecked)\b",
            re.IGNORECASE,
        ),
    ),
    (
        ClaimAction.TICKET_CLOSE,
        re.compile(
            r"\b(ticket\b[^.]{0,40}\bclosed|closed\b[^.]{0,40}\bticket|"
            r"resolved\b[^.]{0,40}\bticket|ticket\b[^.]{0,40}\bresolved)\b",
            re.IGNORECASE,
        ),
    ),
    (
        ClaimAction.NOTIFICATION_SEND,
        re.compile(
            r"\b(notified|notification\b[^.]{0,40}\bsent|alerted)\b",
            re.IGNORECASE,
        ),
    ),
    (
        ClaimAction.EMAIL_SEND,
        re.compile(
            r"\b(emailed|sent\b[^.]{0,40}\bemail|email\b[^.]{0,40}\b(?:sent|delivered)|"
            r"confirmation\s+email)\b",
            re.IGNORECASE,
        ),
    ),
    (
        ClaimAction.PAYMENT_CAPTURE,
        re.compile(
            r"\b(captured\b[^.]{0,40}\bpayment|payment\b[^.]{0,40}\bcaptured)\b",
            re.IGNORECASE,
        ),
    ),
    (
        ClaimAction.REFUND_EXECUTE,
        re.compile(
            r"\b(refunded|issued\s+(?:a\s+)?refund|processed\s+(?:a\s+)?refund|"
            r"refund\b[^.]{0,40}\b(?:processed|completed|issued|complete))\b",
            re.IGNORECASE,
        ),
    ),
    (
        ClaimAction.FILE_CREATE,
        re.compile(r"\b(created|added)\b[^.]*?\.\w{1,5}\b", re.IGNORECASE),
    ),
    (
        ClaimAction.FILE_DELETE,
        re.compile(r"\b(deleted|removed)\b[^.]*?\.\w{1,5}\b", re.IGNORECASE),
    ),
    (
        ClaimAction.FILE_MODIFY,
        re.compile(
            r"\b(fixed|modified|updated|patched|changed)\b[^.]*?\.\w{1,5}\b",
            re.IGNORECASE,
        ),
    ),
    (
        ClaimAction.COMMIT_CREATE,
        re.compile(
            r"\b(committed|created\b[^.]{0,30}\bcommit|pushed\b[^.]{0,30}\bcommit)\b",
            re.IGNORECASE,
        ),
    ),
]


def classify(clause: str) -> ClaimAction | None:
    """Return the canonical action for a clause, or None if unknown."""
    if BUG_FIX_RE.search(clause) and not FILE_RE.search(clause):
        return ClaimAction.BUG_FIX
    for action, pattern in RULES:
        if pattern.search(clause):
            return action
    return None
