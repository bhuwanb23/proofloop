"""Candidate detection — find clauses that assert a completed action."""

from __future__ import annotations

import re

from backend.claim_intelligence.preprocessing import is_noise, preprocess_text, split_clauses

ACTION_VERB_PATTERN = re.compile(
    r"\b("
    r"issued|processed|completed|complete|verified|updated|modified|"
    r"sent|created|closed|refunded|emailed|fixed|applied|validated|"
    r"checked|captured|committed|notified|deleted|removed|patched|"
    r"changed|added|alerted|delivered|resolved|corrected"
    r")\b",
    re.IGNORECASE,
)


def is_candidate(clause: str) -> bool:
    """Return True if the clause contains a completion verb and is not noise."""
    if is_noise(clause):
        return False
    return bool(ACTION_VERB_PATTERN.search(clause))


def detect_candidates(text: str) -> list[str]:
    """Return candidate clauses from a block of text, in order."""
    candidates: list[str] = []
    for sentence in preprocess_text(text):
        for clause in split_clauses(sentence):
            if is_candidate(clause):
                candidates.append(clause)
    return candidates
