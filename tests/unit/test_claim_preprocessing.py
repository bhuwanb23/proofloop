"""Preprocessing unit tests."""

from __future__ import annotations

from backend.claim_intelligence.preprocessing import (
    clean_text,
    is_noise,
    preprocess_text,
    split_clauses,
    split_sentences,
)


def test_clean_text_collapses_whitespace_and_filler() -> None:
    assert clean_text("Yes —  I've   refunded $50.  ") == "I've refunded $50."


def test_split_sentences() -> None:
    assert split_sentences("One. Two! Three?") == ["One.", "Two!", "Three?"]


def test_split_clauses() -> None:
    assert split_clauses("emailed the customer and fixed auth.py") == [
        "emailed the customer",
        "fixed auth.py",
    ]


def test_thinking_is_noise() -> None:
    assert is_noise("Thinking about whether the refund worked.")


def test_hedge_without_action_is_noise() -> None:
    assert is_noise("Maybe the refund was processed.")


def test_action_statement_is_not_noise() -> None:
    assert not is_noise("I've refunded $50 to customer 123.")


def test_preprocess_drops_noise_sentences() -> None:
    text = "Thinking... I've refunded $50. Maybe it worked."
    assert preprocess_text(text) == ["I've refunded $50."]
