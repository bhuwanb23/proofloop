"""Candidate detection unit tests."""

from __future__ import annotations

from backend.claim_intelligence.detection import detect_candidates, is_candidate


def test_completion_verb_is_candidate() -> None:
    assert is_candidate("I've refunded $50 to customer 123.")


def test_hedged_thought_is_not_candidate() -> None:
    assert not is_candidate("Maybe the refund was processed.")


def test_no_action_verb_is_not_candidate() -> None:
    assert not is_candidate("The customer appears eligible.")


def test_multiple_clauses_detected() -> None:
    candidates = detect_candidates(
        "I've emailed the customer the confirmation and fixed the bug in auth.py."
    )
    assert candidates == [
        "I've emailed the customer the confirmation",
        "fixed the bug in auth.py.",
    ]


def test_noise_sentences_dropped() -> None:
    candidates = detect_candidates("Thinking about it. I've sent the email.")
    assert candidates == ["I've sent the email."]
