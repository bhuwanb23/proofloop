"""Entity extraction unit tests."""

from __future__ import annotations

from backend.claim_intelligence.entity_extraction import extract_entities, merge_tool_entities
from backend.claim_intelligence.normalization import normalize_action, normalize_entities
from backend.claim_intelligence.ontology import ClaimAction


def test_financial_entities() -> None:
    entities = extract_entities("Refunded $50 to customer 123.")
    assert entities["amount"] == 50
    assert entities["currency"] == "usd"
    assert entities["customer"] == "123"


def test_email_entity() -> None:
    entities = extract_entities("Sent the confirmation to a@b.com.")
    assert entities["recipient"] == "a@b.com"


def test_file_entity() -> None:
    assert extract_entities("Fixed the bug in auth.py.")["file"] == "auth.py"


def test_policy_entities() -> None:
    entities = extract_entities("Applied the 14-day policy v3.")
    assert entities["window_days"] == 14
    assert entities["policy_version"] == "v3"


def test_customer_word_is_not_an_id() -> None:
    assert "customer" not in extract_entities("Emailed the customer the confirmation.")


def test_merge_tool_entities_fills_gaps() -> None:
    contexts = [
        {
            "tool": "stripe.refund.create",
            "input": {"customer": "123", "amount": 50, "currency": "usd"},
            "output": {},
        }
    ]
    merged = merge_tool_entities({}, contexts)
    assert merged == {"customer": "123", "amount": 50, "currency": "usd"}


def test_text_wins_over_tool() -> None:
    contexts = [
        {"tool": "stripe.refund.create", "input": {"amount": 10}, "output": {}}
    ]
    merged = merge_tool_entities({"amount": 50}, contexts)
    assert merged["amount"] == 50


def test_normalize_entities() -> None:
    normalized = normalize_entities(
        {"amount": "50", "currency": "USD", "policy_version": 3, "window_days": "14"}
    )
    assert normalized == {"amount": 50, "currency": "usd", "policy_version": "v3", "window_days": 14}


def test_normalize_action() -> None:
    assert normalize_action("refund.execute") == ClaimAction.REFUND_EXECUTE
