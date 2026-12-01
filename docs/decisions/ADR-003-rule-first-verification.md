# ADR-003 — Rule-first verification

**Status:** Accepted
**Date:** 2026-12-01

## Context

An LLM-only verifier would be non-deterministic and could hallucinate a pass or fail.
For a trust product, an unauditable verdict is worse than no verdict.

## Decision

The verification core is deterministic and rule-based (80%). The LLM is limited to
claim extraction fallback (20%) and fix prose/prompt generation. The LLM never decides
`VERIFIED` / `FAILED` / `PARTIAL` / `STALE` / `UNKNOWN`.

## Consequences

- Same input plus same artifact state yields the same verdict.
- Every verdict is explainable and testable.
- The LLM can be disabled entirely for the demo (rules-only mode).
- Coverage for ambiguous claims is lower; those are flagged rather than guessed.
