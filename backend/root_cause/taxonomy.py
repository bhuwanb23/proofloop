"""Root cause taxonomy for Stage 5.1."""

from __future__ import annotations

from backend.root_cause.models import RootCauseCategory

CATEGORY_BY_REASON: dict[str, str] = {
    "STALE_POLICY": RootCauseCategory.VERSION_DRIFT,
    "STALE_ARTIFACT": RootCauseCategory.VERSION_DRIFT,
    "MISSING_ARTIFACT": RootCauseCategory.MISSING_INTEGRATION,
    "MISSING_CODE_CHANGE": RootCauseCategory.IMPLEMENTATION_ERROR,
    "WRONG_FILE": RootCauseCategory.IMPLEMENTATION_ERROR,
    "DOCS_ONLY_COMMIT": RootCauseCategory.IMPLEMENTATION_ERROR,
    "AMOUNT_MISMATCH": RootCauseCategory.IMPLEMENTATION_ERROR,
    "CUSTOMER_MISMATCH": RootCauseCategory.IMPLEMENTATION_ERROR,
    "PAYMENT_MISMATCH": RootCauseCategory.MISSING_INTEGRATION,
    "STATUS_MISMATCH": RootCauseCategory.STATE_SYNC,
    "MISSING_POLICY": RootCauseCategory.MISSING_INTEGRATION,
    "RULE_MISMATCH": RootCauseCategory.CONFIGURATION,
    "POLICY_VIOLATION": RootCauseCategory.CONFIGURATION,
    "DECISION_MISMATCH": RootCauseCategory.CONFIGURATION,
    "PARTIAL_POLICY": RootCauseCategory.CONFIGURATION,
    "METADATA_MISMATCH": RootCauseCategory.CONFIGURATION,
    "COMMIT_NOT_FOUND": RootCauseCategory.IMPLEMENTATION_ERROR,
    "REVERTED_CHANGE": RootCauseCategory.STATE_SYNC,
    "PARTIAL_CHANGE": RootCauseCategory.IMPLEMENTATION_ERROR,
    "FILE_NOT_CREATED": RootCauseCategory.IMPLEMENTATION_ERROR,
    "FILE_NOT_DELETED": RootCauseCategory.IMPLEMENTATION_ERROR,
    "FILE_PREEXISTED": RootCauseCategory.IMPLEMENTATION_ERROR,
    "NO_CHANGE": RootCauseCategory.IMPLEMENTATION_ERROR,
    "AMBIGUOUS_FIX": RootCauseCategory.IMPLEMENTATION_ERROR,
    "NOTIFICATION_NOT_FOUND": RootCauseCategory.MISSING_INTEGRATION,
    "NOTIFICATION_FAILED": RootCauseCategory.MISSING_INTEGRATION,
    "DELIVERY_STATUS_IGNORED": RootCauseCategory.MISSING_INTEGRATION,
    "NOTIFICATION_PENDING": RootCauseCategory.STATE_SYNC,
    "CURRENCY_MISMATCH": RootCauseCategory.IMPLEMENTATION_ERROR,
}

CONFIDENCE_BY_REASON: dict[str, float] = {
    "STALE_POLICY": 0.98,
    "MISSING_ARTIFACT": 0.94,
    "WRONG_FILE": 0.96,
    "MISSING_CODE_CHANGE": 0.99,
    "AMOUNT_MISMATCH": 0.95,
    "NOTIFICATION_NOT_FOUND": 0.98,
    "DELIVERY_STATUS_IGNORED": 0.96,
}


def category_for(reason_code: str | None, source: str) -> str:
    if reason_code in CATEGORY_BY_REASON:
        return CATEGORY_BY_REASON[reason_code]
    return RootCauseCategory.IMPLEMENTATION_ERROR


def confidence_for(reason_code: str | None) -> float:
    return CONFIDENCE_BY_REASON.get(reason_code or "", 0.55)
