"""Confidence scoring — explainable, fixed bands."""

from __future__ import annotations

RULE_BASED_MATCH = 0.95
TOOL_EVIDENCE = 0.99
MIXED_SIGNAL = 0.70
LLM_INFERRED = 0.60


def score_confidence(has_tool_evidence: bool = False, llm_used: bool = False) -> float:
    """Return a confidence score based on how the claim was produced."""
    if llm_used:
        return LLM_INFERRED
    if has_tool_evidence:
        return TOOL_EVIDENCE
    return RULE_BASED_MATCH
