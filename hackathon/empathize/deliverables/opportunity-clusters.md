# Opportunity Clusters (10)

Grouping the 22 scored opportunities into 10 clusters.

## Cluster 1 — Silent Failure Detection (Score leader)
- Opportunities: O1 (silent-failure detector), O17 (failure-mode discovery + fix handoff), O19 (auto eval from traffic)
- Pain: A2,A9,A13,T1,T2
- Theme: agents finish green but wrong; users find out first; evals abandoned.
- Combined score: 43+42+42 = 127 (avg 42.3)

## Cluster 2 — Cost Opacity & Leak Detection
- Opportunities: O2 (per-agent/per-task cost attribution), O21 (retry-loop circuit breaker)
- Pain: A12,C10,C11,C13,X7,X8,X9,X10,X11
- Theme: aggregate usage only; retry loops burn money; no per-agent breakdown.
- Combined: 41+40 = 81

## Cluster 3 — Action Verification (Irreversible "Done" Proof)
- Opportunities: O3 (irreversible-action proof), O4 (context-drift guard, adjacent)
- Pain: A7,A8,A10,A14
- Theme: can't tell if action happened; context drift in long runs.
- Combined: 41+39 = 80

## Cluster 4 — MCP Tool Bloat
- Opportunities: O5 (MCP tool-bloat analyzer)
- Pain: A16,A17,A18,A19,A21,A25
- Theme: token/memory/concurrency/silent omission in MCP.
- Combined: 41

## Cluster 5 — AI Code Correctness / Verification
- Opportunities: O7 (AI code correctness verifier), O8 (dead-code detector, below threshold)
- Pain: C1,C2,C3,C5
- Theme: LLMs present correct-looking solutions; trust deficit; verification > generation.
- Combined: 41+38 = 79

## Cluster 6 — AI-Built App Launch Readiness
- Opportunities: O10 (launch-readiness auditor), O11 (launch verdict + fix handoff)
- Pain: X1,X2,X3,T4,X4
- Theme: RLS/secrets/webhooks/tenant gaps; verdict model.
- Combined: 42+36 = 78

## Cluster 7 — Silent Background-Job Failures
- Opportunities: O9 (silent bg-job alerter)
- Pain: F8
- Theme: cron ran, hit timeout, logged to file nobody checks; no retry/alert.
- Combined: 41

## Cluster 8 — AI Memory / Temporal Validity
- Opportunities: O15 (temporal validity + versioning), O16 (retrieval at moment of need)
- Pain: K4,K5,K6,K1,K3
- Theme: similarity≠truth; stale facts; re-explaining to AI; retrieval at need.
- Combined: 41+41 = 82

## Cluster 9 — Onboarding Error Prevention
- Opportunities: O13 (onboarding error catcher)
- Pain: F3,F4
- Theme: small stuff missed; checklist graveyard; reminders.
- Combined: 40

## Cluster 10 — Agent Capability Scoping / Prod Safety
- Opportunities: O6 (capability scoping enforcer), O20 (prod safety, below threshold)
- Pain: C8,F11
- Theme: don't give LLMs keys to prod; OWASP basics for AI-built apps.
- Combined: 38+38 = 76

**10 clusters ✓.** Top clusters by combined score: Silent Failure (127), Cost (81), Memory (82), Action Verification (80), Code Correctness (79), Launch Readiness (78), MCP Bloat (41), Bg-Job (41), Onboarding (40), Capability Scoping (76).
