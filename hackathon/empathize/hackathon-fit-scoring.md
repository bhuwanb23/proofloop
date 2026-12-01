# Hackathon Fit Scoring

Scoring each candidate direction on hackathon-specific factors (1-5 each):
Innovation & Originality | Usefulness & Impact (tie-breaker) | Implementation & Functionality | Design & Presentation (demoability) | Buildability in 2 weeks | Story clarity (1-sentence explainability)

| Direction | Innovation | Usefulness | Impl | Design/Demo | Buildable | Story | **Total (/30)** |
|---|---|---|---|---|---|---|---|
| A SilentFail | 4 | 5 | 4 | 5 | 4 | 5 | **27** |
| B CostLens | 3 | 5 | 4 | 5 | 4 | 5 | **26** |
| C LaunchGuard AI | 3 | 5 | 4 | 5 | 5 | 5 | **27** |
| D MemValid | 5 | 4 | 3 | 3 | 3 | 3 | **21** |
| E ActionProof | 4 | 5 | 4 | 5 | 4 | 4 | **26** |

## Notes
- A & C tie at 27. A wins on Innovation (silent failures are the #1 unsolved pain; three.dev validates but repo-aware/local differentiates). C wins on Buildability (static analysis of a repo is very buildable; clear checks).
- B (26) is a strong contender — surprise-bill stories are universal and highly demoable.
- E (26) overlaps with A; if A chosen, E folds in as a feature.
- D (21) is technically impressive but harder to demo impact in 2 min and heavier to build; better as a stretch/Phase-2 idea.

## Recommendation
Top 3: **A (SilentFail), C (LaunchGuard AI), B (CostLens)**.
- If forced to pick one: **A** — highest single pain score (43), clear user (AI builders, judges are AI builders), measurable before/after demo, and folds in cost attribution (B) + action verification (E) as features. Alternatively **C** if you want maximum buildability + lowest risk.

## Tie-break guidance (Usefulness & Impact is the tie-breaker)
Both A and C score 5 on Usefulness. A's pain (silent failures) is the #1 complaint across all 4 sources (Reddit/HN/GitHub/PH). C's pain (launch readiness) is validated by a monetized category but slightly more niche (solo founders shipping AI apps). A edges out on breadth of affected users.
