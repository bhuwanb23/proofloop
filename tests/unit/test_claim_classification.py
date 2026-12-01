"""Classification unit tests."""

from __future__ import annotations

import pytest
from backend.claim_intelligence.classification import classify
from backend.claim_intelligence.ontology import ClaimAction


@pytest.mark.parametrize(
    ("clause", "expected"),
    [
        ("I've refunded $50 to customer 123.", ClaimAction.REFUND_EXECUTE),
        ("The refund is complete.", ClaimAction.REFUND_EXECUTE),
        ("Issued a refund of $50.", ClaimAction.REFUND_EXECUTE),
        ("I've emailed the customer the confirmation.", ClaimAction.EMAIL_SEND),
        ("I've applied the 14-day refund policy.", ClaimAction.POLICY_APPLY),
        ("Policy version 4 validated.", ClaimAction.POLICY_VALIDATE),
        ("Checked the refund policy.", ClaimAction.POLICY_CHECK),
        ("Closed the ticket.", ClaimAction.TICKET_CLOSE),
        ("Captured the payment.", ClaimAction.PAYMENT_CAPTURE),
        ("Fixed the bug in auth.py.", ClaimAction.FILE_MODIFY),
        ("Authentication bug fixed.", ClaimAction.BUG_FIX),
        ("Issue corrected.", ClaimAction.BUG_FIX),
        ("The payment bug was resolved.", ClaimAction.BUG_FIX),
        ("Created auth.py.", ClaimAction.FILE_CREATE),
        ("Deleted auth.py.", ClaimAction.FILE_DELETE),
        ("Committed the changes.", ClaimAction.COMMIT_CREATE),
    ],
)
def test_classification(clause: str, expected: ClaimAction) -> None:
    assert classify(clause) == expected


def test_approval_is_not_execution() -> None:
    """'Refund approved' must not be treated as 'refund issued'."""
    assert classify("I approved the refund.") is None


def test_unknown_action_returns_none() -> None:
    assert classify("The customer seems happy.") is None
