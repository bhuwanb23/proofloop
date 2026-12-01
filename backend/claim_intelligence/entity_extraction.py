"""Entity extraction — turn clauses and tool calls into structured payloads."""

from __future__ import annotations

import re
from typing import Any

from backend.claim_intelligence.ontology import TOOL_ENTITY_KEYS

AMOUNT_RE = re.compile(r"\$\s?([0-9]+(?:[.,][0-9]{1,2})?)")
AMOUNT_WORD_RE = re.compile(r"\b([0-9]+(?:[.,][0-9]{1,2})?)\s*(?:usd|dollars?)\b", re.IGNORECASE)
CURRENCY_RE = re.compile(r"\b(usd|eur|gbp|inr|dollars?)\b", re.IGNORECASE)
CUSTOMER_RE = re.compile(r"\bcustomer\s*#?\s*([A-Za-z0-9_-]+)", re.IGNORECASE)
CUST_ID_RE = re.compile(r"\b(cust_[A-Za-z0-9]+)\b")
ORDER_RE = re.compile(r"\border\s*#?\s*([A-Za-z0-9_-]+)", re.IGNORECASE)
EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
FILE_RE = re.compile(
    r"\b([\w./-]+\.(?:py|js|jsx|ts|tsx|json|md|yml|yaml|go|java|rb|rs|sql|sh))\b"
)
POLICY_VERSION_RE = re.compile(r"\b(?:policy\s+v(\d+)|v(\d+)\s+policy)\b", re.IGNORECASE)
WINDOW_DAYS_RE = re.compile(r"\b(\d+)[\s-]?day\b", re.IGNORECASE)
TICKET_RE = re.compile(r"\bticket\s*#?\s*([A-Za-z0-9_-]+)", re.IGNORECASE)
COMMIT_RE = re.compile(r"\bcommit\s+([0-9a-f]{7,40})\b", re.IGNORECASE)

NON_ID_WORDS = {"the", "a", "an", "this", "that", "their", "its", "our"}


def _to_number(raw: str) -> int | float:
    value = float(raw.replace(",", "."))
    return int(value) if value.is_integer() else value


def extract_entities(text: str) -> dict[str, Any]:
    """Extract domain entities from a claim clause."""
    entities: dict[str, Any] = {}

    amount_match = AMOUNT_RE.search(text) or AMOUNT_WORD_RE.search(text)
    if amount_match:
        entities["amount"] = _to_number(amount_match.group(1))
        entities.setdefault("currency", "usd")

    currency_match = CURRENCY_RE.search(text)
    if currency_match:
        raw_currency = currency_match.group(1).lower()
        entities["currency"] = "usd" if raw_currency.startswith("dollar") else raw_currency

    cust_id_match = CUST_ID_RE.search(text)
    if cust_id_match:
        entities["customer"] = cust_id_match.group(1)
    else:
        customer_match = CUSTOMER_RE.search(text)
        if customer_match and customer_match.group(1).lower() not in NON_ID_WORDS:
            entities["customer"] = customer_match.group(1)

    order_match = ORDER_RE.search(text)
    if order_match and order_match.group(1).lower() not in NON_ID_WORDS:
        entities["order"] = order_match.group(1)

    email_match = EMAIL_RE.search(text)
    if email_match:
        entities["recipient"] = email_match.group(0)

    file_match = FILE_RE.search(text)
    if file_match:
        entities["file"] = file_match.group(1)

    policy_match = POLICY_VERSION_RE.search(text)
    if policy_match:
        version = policy_match.group(1) or policy_match.group(2)
        entities["policy_version"] = f"v{version}"

    window_match = WINDOW_DAYS_RE.search(text)
    if window_match:
        entities["window_days"] = int(window_match.group(1))

    ticket_match = TICKET_RE.search(text)
    if ticket_match and ticket_match.group(1).lower() not in NON_ID_WORDS:
        entities["ticket"] = ticket_match.group(1)

    commit_match = COMMIT_RE.search(text)
    if commit_match:
        entities["commit"] = commit_match.group(1)

    return entities


def merge_tool_entities(
    entities: dict[str, Any], contexts: list[dict[str, Any]]
) -> dict[str, Any]:
    """Fill missing entities from corroborating tool calls (text wins)."""
    merged = dict(entities)
    for context in contexts:
        tool = context.get("tool", "")
        mapping = TOOL_ENTITY_KEYS.get(tool, {})
        payload = {**context.get("input", {}), **context.get("output", {})}
        for source_key, target_key in mapping.items():
            if target_key in merged:
                continue
            value = payload.get(source_key)
            if value not in (None, ""):
                merged[target_key] = value
    return merged
