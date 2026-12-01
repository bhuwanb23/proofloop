"""Claim ontology — the controlled vocabulary for the MVP.

Four categories only: financial, communication, policy, code.
System actions (deployment, database) are intentionally excluded from the MVP.
"""

from __future__ import annotations

from enum import StrEnum

from backend.core.taxonomy import ClaimType


class ClaimAction(StrEnum):
    """Normalized claim actions (the canonical vocabulary)."""

    # Financial
    REFUND_EXECUTE = "refund.execute"
    PAYMENT_CAPTURE = "payment.capture"
    PAYMENT_CANCEL = "payment.cancel"
    INVOICE_CREATE = "invoice.create"
    CHARGE_CREATE = "charge.create"

    # Communication
    EMAIL_SEND = "email.send"
    NOTIFICATION_SEND = "notification.send"
    TICKET_CLOSE = "ticket.close"
    MESSAGE_SEND = "message.send"

    # Policy
    POLICY_VALIDATE = "policy.validate"
    POLICY_APPLY = "policy.apply"
    POLICY_CHECK = "policy.check"

    # Code
    FILE_MODIFY = "file.modify"
    FILE_CREATE = "file.create"
    FILE_DELETE = "file.delete"
    COMMIT_CREATE = "commit.create"
    BUG_FIX = "bug.fix"
    PULLREQUEST_CREATE = "pullrequest.create"


ACTION_CATEGORY: dict[ClaimAction, ClaimType] = {
    ClaimAction.REFUND_EXECUTE: ClaimType.REFUND,
    ClaimAction.PAYMENT_CAPTURE: ClaimType.REFUND,
    ClaimAction.PAYMENT_CANCEL: ClaimType.REFUND,
    ClaimAction.INVOICE_CREATE: ClaimType.REFUND,
    ClaimAction.CHARGE_CREATE: ClaimType.REFUND,
    ClaimAction.EMAIL_SEND: ClaimType.NOTIFICATION,
    ClaimAction.NOTIFICATION_SEND: ClaimType.NOTIFICATION,
    ClaimAction.TICKET_CLOSE: ClaimType.NOTIFICATION,
    ClaimAction.MESSAGE_SEND: ClaimType.NOTIFICATION,
    ClaimAction.POLICY_VALIDATE: ClaimType.POLICY_APPLY,
    ClaimAction.POLICY_APPLY: ClaimType.POLICY_APPLY,
    ClaimAction.POLICY_CHECK: ClaimType.POLICY_APPLY,
    ClaimAction.FILE_MODIFY: ClaimType.FILE_CHANGE,
    ClaimAction.FILE_CREATE: ClaimType.FILE_CHANGE,
    ClaimAction.FILE_DELETE: ClaimType.FILE_CHANGE,
    ClaimAction.COMMIT_CREATE: ClaimType.FILE_CHANGE,
    ClaimAction.BUG_FIX: ClaimType.FILE_CHANGE,
    ClaimAction.PULLREQUEST_CREATE: ClaimType.FILE_CHANGE,
}

# Each entry is a list of "any-of" groups. Every group must be satisfied.
REQUIRED_ENTITIES: dict[ClaimAction, tuple[tuple[str, ...], ...]] = {
    ClaimAction.REFUND_EXECUTE: (("amount",),),
    ClaimAction.PAYMENT_CAPTURE: (("amount",),),
    ClaimAction.CHARGE_CREATE: (("amount",),),
    ClaimAction.EMAIL_SEND: (("recipient",),),
    ClaimAction.NOTIFICATION_SEND: (("recipient", "customer"),),
    ClaimAction.TICKET_CLOSE: (("ticket",),),
    ClaimAction.POLICY_VALIDATE: (("policy_version", "window_days"),),
    ClaimAction.POLICY_APPLY: (("policy_version", "window_days"),),
    ClaimAction.POLICY_CHECK: (("policy_version", "window_days"),),
    ClaimAction.FILE_MODIFY: (("file",),),
    ClaimAction.FILE_CREATE: (("file",),),
    ClaimAction.FILE_DELETE: (("file",),),
    ClaimAction.COMMIT_CREATE: (("commit",),),
    # A bug-fix claim is often ambiguous by design: the agent rarely names the
    # file. The Git connector resolves the target from the changed code instead.
    ClaimAction.BUG_FIX: (),
}

# Tools corroborate a claim (they do not create claims on their own).
TOOL_TO_ACTION: dict[str, ClaimAction] = {
    "stripe.refund.create": ClaimAction.REFUND_EXECUTE,
    "stripe.charge.create": ClaimAction.CHARGE_CREATE,
    "stripe.payment.capture": ClaimAction.PAYMENT_CAPTURE,
    "email.send": ClaimAction.EMAIL_SEND,
    "notification.send": ClaimAction.NOTIFICATION_SEND,
    "ticket.close": ClaimAction.TICKET_CLOSE,
    "repo.edit": ClaimAction.FILE_MODIFY,
    "git.commit": ClaimAction.COMMIT_CREATE,
    "policy.lookup": ClaimAction.POLICY_APPLY,
    "policy.read": ClaimAction.POLICY_APPLY,
}

# Entity keys copied from a tool call into a claim when the text lacks them.
TOOL_ENTITY_KEYS: dict[str, dict[str, str]] = {
    "stripe.refund.create": {"customer": "customer", "amount": "amount", "currency": "currency"},
    "stripe.charge.create": {"customer": "customer", "amount": "amount", "currency": "currency"},
    "stripe.payment.capture": {"customer": "customer", "amount": "amount", "currency": "currency"},
    "email.send": {"to": "recipient", "template": "template"},
    "notification.send": {"to": "recipient", "template": "template"},
    "ticket.close": {"ticket": "ticket"},
    "repo.edit": {"file": "file"},
    "git.commit": {"commit": "commit", "file": "file"},
    "policy.lookup": {"policy_version": "policy_version", "window_days": "window_days"},
    "policy.read": {"policy_version": "policy_version", "window_days": "window_days"},
}
