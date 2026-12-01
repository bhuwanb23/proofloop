"""Preprocessing — clean traces and remove non-claim noise."""

from __future__ import annotations

import re

# Leading phrases that are thoughts, not assertions.
NOISE_PREFIXES = (
    "thinking",
    "analyzing",
    "analysing",
    "let's inspect",
    "lets inspect",
    "let me",
    "let's",
    "i should",
    "i think",
    "i'll check",
    "i will check",
    "maybe",
    "perhaps",
    "possibly",
    "looking at",
    "checking",
)

HEDGE_WORDS = {
    "maybe",
    "perhaps",
    "possibly",
    "might",
    "could",
    "probably",
    "appears",
    "seems",
}

SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")
CLAUSE_SPLIT = re.compile(r"\s+(?:and|then)\s+", re.IGNORECASE)
LEADING_FILLER = re.compile(r"^(?:yes|ok|okay|sure|certainly|great|done)[\s,—-]+", re.IGNORECASE)


def clean_text(text: str) -> str:
    """Collapse whitespace and strip leading filler."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    cleaned = LEADING_FILLER.sub("", cleaned)
    return cleaned.strip()


def is_noise(sentence: str) -> bool:
    """Return True if a sentence is a thought, hedge, or filler."""
    lowered = sentence.strip().lower().lstrip("-* ")
    if not lowered:
        return True
    if any(lowered.startswith(prefix) for prefix in NOISE_PREFIXES):
        return True
    words = set(re.findall(r"[a-z']+", lowered))
    return bool(words & HEDGE_WORDS) and not re.search(
        r"\b(issued|processed|completed|sent|refunded|emailed|fixed|applied|verified)\b",
        lowered,
    )


def split_sentences(text: str) -> list[str]:
    """Split text into sentences."""
    return [part.strip() for part in SENTENCE_SPLIT.split(text) if part.strip()]


def split_clauses(sentence: str) -> list[str]:
    """Split a sentence into action clauses (joined by 'and'/'then')."""
    return [part.strip() for part in CLAUSE_SPLIT.split(sentence) if part.strip()]


def preprocess_text(text: str) -> list[str]:
    """Return cleaned, non-noise sentences."""
    cleaned = clean_text(text)
    return [sentence for sentence in split_sentences(cleaned) if not is_noise(sentence)]
