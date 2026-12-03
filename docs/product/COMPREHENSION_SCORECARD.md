# Comprehension Scorecard (Stage 8.3)

Scoring template for the 30-second comprehension test. One row per participant.
Target: 45+/50 per participant, 80%+ of participants above 40.

## Scoring Dimensions (0-10 each)

| Dimension | 0 | 5 | 10 |
|---|---|---|---|
| Understanding | No idea | Vague | "Checks AI claims against reality" |
| Problem Clarity | No idea | Vague | "Customers find failures first" |
| Differentiation | "Looks like monitoring" | "Kind of different" | "Verifies reality, not traces" |
| Outcome Clarity | No idea | Vague | "386 → 16, 95.8%" |
| Memorability | Cannot repeat | Partial | One-line pitch verbatim |

Maximum: 50.

## Target Bands

| Band | Score | Meaning |
|---|---:|---|
| Excellent | 45+ | Ready for judges |
| Good | 40+ | Acceptable |
| Risky | 35-39 | Messaging needs work |
| Rework Needed | Below 35 | Rework messaging before testing again |

## Participant Scorecard

| Tester ID | Group | Understanding | Problem | Differentiation | Outcome | Memorability | Total | Band |
|---|---|---:|---:|---:|---:|---:|---:|---|
| T01 | A/B/C | /10 | /10 | /10 | /10 | /10 | /50 | |
| T02 | | /10 | /10 | /10 | /10 | /10 | /50 | |
| T03 | | /10 | /10 | /10 | /10 | /10 | /50 | |
| T04 | | /10 | /10 | /10 | /10 | /10 | /50 | |
| T05 | | /10 | /10 | /10 | /10 | /10 | /50 | |
| T06 | | /10 | /10 | /10 | /10 | /10 | /50 | |
| T07 | | /10 | /10 | /10 | /10 | /10 | /50 | |
| T08 | | /10 | /10 | /10 | /10 | /10 | /50 | |
| T09 | | /10 | /10 | /10 | /10 | /10 | /50 | |
| T10 | | /10 | /10 | /10 | /10 | /10 | /50 | |

Minimum 10 participants. Add rows as needed.

## Aggregate Scorecard

| Metric | Target | Actual |
|---|---:|---:|
| Participants tested | ≥ 10 | |
| Engineers (Group A) | ≥ 1 | |
| PMs/Founders (Group B) | ≥ 1 | |
| Non-technical (Group C) | ≥ 1 | |
| Can explain product | ≥ 80% | |
| Understand customer problem | ≥ 80% | |
| Understand before/after value | ≥ 80% | |
| Understand Policy Drift | ≥ 80% | |
| Differentiate from observability | ≥ 80% | |
| Average score | ≥ 40 | |
| Participants at 45+ | ≥ 50% | |
| LangSmith Test pass rate | ≥ 80% | |
| Memory Test (product name) | ≥ 80% | |
| Memory Test (one-line) | ≥ 80% | |

## Per-Question Results (aggregate)

| Question | Ideal/acceptable answer rate | Target |
|---|---:|---:|
| Q1 What does this product do? | | ≥ 80% |
| Q2 What problem is being solved? | | ≥ 80% |
| Q3 What is Policy Drift? | | ≥ 80% |
| Q4 Why is 386 important? | | ≥ 80% |
| Q5 What happened after the fix? | | ≥ 80% |

## LangSmith Test Results

| Tester ID | Answer | Pass (Yes/No) |
|---|---|---|
| | | |

Pass = answer contains "verifies reality" or equivalent, not "monitoring/tracing".

## Memory Test Results (10 minutes later)

| Tester ID | Product name recalled? | One-line recalled? | Bonus: Policy Drift? |
|---|---|---|---|
| | | | |

## Notes

- Record verbatim answers; do not paraphrase during scoring.
- Score immediately after the 30-second exposure, before any discussion.
- Re-run after every messaging change and log deltas in
  [MESSAGING_FIXES.md](./MESSAGING_FIXES.md).