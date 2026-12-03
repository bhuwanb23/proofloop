"""Verification rule catalog.

Rules are selected deterministically by claim type. Each rule maps to a check the
relevant connector performs; the engine records which rules were applied so the
verdict is auditable.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RuleDefinition:
    rule_id: str
    description: str
    source: str


RULES: list[RuleDefinition] = [
    # Stripe
    RuleDefinition("stripe.existence", "Matching financial object exists.", "stripe"),
    RuleDefinition("stripe.customer", "Customer matches the claim.", "stripe"),
    RuleDefinition("stripe.currency", "Currency matches the claim.", "stripe"),
    RuleDefinition("stripe.amount", "Amount matches the claim.", "stripe"),
    RuleDefinition("stripe.payment_binding", "Artifact is bound to the claimed payment.", "stripe"),
    RuleDefinition("stripe.status", "Financial object status supports the claim.", "stripe"),
    RuleDefinition("stripe.recency", "Evidence is not older than the claim reference time.", "stripe"),
    # Policy
    RuleDefinition("policy.version", "Active policy version matches the claim.", "policy"),
    RuleDefinition("policy.rule_values", "Claimed rule values match the active rules.", "policy"),
    RuleDefinition("policy.decision", "Claimed decision matches the rules' required decision.", "policy"),
    RuleDefinition("policy.completeness", "All required policy rules were evaluated.", "policy"),
    RuleDefinition("policy.identity", "Claimed policy document matches the active policy.", "policy"),
    # Git (file)
    RuleDefinition("git.file_existence", "Claimed file exists in the repository.", "git"),
    RuleDefinition("git.change_in_range", "Claimed change exists in the selected range.", "git"),
    RuleDefinition("git.path_match", "Claimed path resolves to a changed path.", "git"),
    RuleDefinition("git.operation", "Claimed operation matches the recorded change status.", "git"),
    RuleDefinition("git.metadata_commit", "Claimed commit actually contains the change.", "git"),
    # Git (commit)
    RuleDefinition("git.commit_existence", "Claimed commit exists in the repository.", "git"),
    # Git (bug fix)
    RuleDefinition("git.code_change", "A code change exists in the range.", "git"),
    RuleDefinition("git.topic_relevance", "Changed code relates to the claimed fix.", "git"),
    RuleDefinition("git.commit_corroboration", "Commit message corroborates the fix.", "git"),
    # Git (notification)
    RuleDefinition("git.notification_entry", "A matching notification entry exists.", "git"),
    RuleDefinition("git.notification_status", "Notification delivery status supports the claim.", "git"),
]


RULES_BY_ACTION: dict[str, list[str]] = {
    "refund.execute": [
        "stripe.existence", "stripe.customer", "stripe.currency", "stripe.amount",
        "stripe.payment_binding", "stripe.status", "stripe.recency",
    ],
    "payment.capture": [
        "stripe.existence", "stripe.customer", "stripe.currency", "stripe.amount",
        "stripe.status", "stripe.recency",
    ],
    "charge.create": [
        "stripe.existence", "stripe.customer", "stripe.currency", "stripe.amount",
        "stripe.status", "stripe.recency",
    ],
    "policy.validate": ["policy.version", "policy.rule_values", "policy.decision", "policy.completeness", "policy.identity"],
    "policy.apply": ["policy.version", "policy.rule_values", "policy.decision", "policy.completeness", "policy.identity"],
    "policy.check": ["policy.version", "policy.rule_values", "policy.decision", "policy.completeness", "policy.identity"],
    "file.modify": ["git.file_existence", "git.change_in_range", "git.path_match", "git.operation", "git.metadata_commit"],
    "file.create": ["git.file_existence", "git.change_in_range", "git.path_match", "git.operation", "git.metadata_commit"],
    "file.delete": ["git.file_existence", "git.change_in_range", "git.path_match", "git.operation", "git.metadata_commit"],
    "commit.create": ["git.commit_existence"],
    "bug.fix": ["git.code_change", "git.topic_relevance", "git.commit_corroboration"],
    "email.send": ["git.notification_entry", "git.notification_status"],
    "notification.send": ["git.notification_entry", "git.notification_status"],
    "message.send": ["git.notification_entry", "git.notification_status"],
}


def rules_for(action: str) -> list[str]:
    return list(RULES_BY_ACTION.get(action, []))


def all_rules() -> list[RuleDefinition]:
    return list(RULES)


REASON_TO_RULE: dict[str, str] = {
    "MISSING_ARTIFACT": "stripe.existence",
    "CUSTOMER_MISMATCH": "stripe.customer",
    "CURRENCY_MISMATCH": "stripe.currency",
    "AMOUNT_MISMATCH": "stripe.amount",
    "PAYMENT_MISMATCH": "stripe.payment_binding",
    "STATUS_MISMATCH": "stripe.status",
    "STALE_ARTIFACT": "stripe.recency",
    "MISSING_POLICY": "policy.version",
    "STALE_POLICY": "policy.version",
    "RULE_MISMATCH": "policy.rule_values",
    "MINOR_RULE_VARIANCE": "policy.rule_values",
    "POLICY_VIOLATION": "policy.decision",
    "DECISION_MISMATCH": "policy.decision",
    "PARTIAL_POLICY": "policy.completeness",
    "METADATA_MISMATCH": "policy.identity",
    "FILE_NOT_FOUND": "git.file_existence",
    "FILE_NOT_DELETED": "git.operation",
    "FILE_NOT_CREATED": "git.operation",
    "NO_CHANGE": "git.change_in_range",
    "WRONG_FILE": "git.topic_relevance",
    "MISSING_CODE_CHANGE": "git.code_change",
    "DOCS_ONLY_COMMIT": "git.code_change",
    "AMBIGUOUS_FIX": "git.commit_corroboration",
    "COMMIT_NOT_FOUND": "git.commit_existence",
    "REVERTED_CHANGE": "git.change_in_range",
    "PARTIAL_CHANGE": "git.path_match",
    "FILE_PREEXISTED": "git.operation",
    "NOTIFICATION_NOT_FOUND": "git.notification_entry",
    "NOTIFICATION_FAILED": "git.notification_status",
    "DELIVERY_STATUS_IGNORED": "git.notification_status",
    "NOTIFICATION_PENDING": "git.notification_status",
}


def triggered_rules(source: str, reason_code: str | None, claim_type: str) -> list[str]:
    if reason_code is None:
        return []
    rule = REASON_TO_RULE.get(reason_code)
    if rule is None:
        return []
    # Ensure the rule belongs to the selected rule set for the action.
    selected = set(rules_for(claim_type))
    if rule not in selected:
        # Fall back to a source-appropriate existence rule.
        return []
    return [rule]
