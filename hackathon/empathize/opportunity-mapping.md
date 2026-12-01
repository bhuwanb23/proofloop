# Opportunity Mapping

## Opportunity Scorecard
Opportunity Score = Severity + Frequency + (Current Solutions Bad?) + Demoability + (Buildable in 2 weeks). Threshold: **40+** moves forward.

## 22 Opportunities (scored)

| # | Opportunity | Pain IDs | Sev | Freq | SolBad | Demo | Build | **Score** |
|---|---|---|---|---|---|---|---|---|
| O1 | Silent-failure detector for AI agents (finish-green-but-wrong) | A2,A9,A13,T1 | 9 | 9 | 9 | 9 | 7 | **43** |
| O2 | Per-agent/per-task cost attribution & leak detection | A12,C10,C11,C13,X7,X9,X10,X11 | 9 | 8 | 9 | 8 | 7 | **41** |
| O3 | Irreversible-action proof (artifact-based "done" verification) | A7 | 9 | 8 | 9 | 8 | 7 | **41** |
| O4 | Context-drift guard (restating goal at checkpoints, recap) | A8,A10,A14 | 9 | 9 | 8 | 7 | 6 | **39** |
| O5 | MCP tool-bloat analyzer (token/memory/concurrency) | A16,A17,A18,A19,A21,A25 | 9 | 8 | 9 | 8 | 7 | **41** |
| O6 | Agent capability scoping / "don't give keys to prod" enforcer | C8 | 10 | 5 | 9 | 8 | 6 | **38** |
| O7 | AI code correctness verifier (verification > generation) | C5,C1,C2,C3 | 9 | 9 | 9 | 7 | 7 | **41** |
| O8 | Dead-code / code-pollution detector for AI-generated code | C1,C2 | 8 | 8 | 8 | 7 | 7 | **38** |
| O9 | Silent background-job failure alerter (no alert/retry) | F8 | 9 | 7 | 9 | 8 | 8 | **41** |
| O10 | AI-built app launch-readiness auditor (RLS/secrets/webhooks) | X1,X2,X3,T4 | 9 | 8 | 8 | 9 | 8 | **42** |
| O11 | Launch verdict + fix handoff (ready/harden/rescue/rebuild) | X2,X4 | 7 | 7 | 7 | 8 | 7 | **36** |
| O12 | Security questionnaire auto-filler | F7 | 8 | 6 | 8 | 7 | 7 | **36** |
| O13 | Onboarding error catcher (checklist that actually reminds) | F3,F4 | 8 | 7 | 9 | 8 | 8 | **40** |
| O14 | CRM/billing sync reconciler | F9,F10 | 8 | 7 | 8 | 7 | 7 | **37** |
| O15 | AI memory: temporal validity + versioning (facts vs ephemera) | K4,K5,K6 | 9 | 9 | 9 | 8 | 6 | **41** |
| O16 | "Retrieval at moment of need" knowledge assistant | K1,K3,K6 | 8 | 9 | 9 | 8 | 7 | **41** |
| O17 | Agent failure-mode discovery + fix handoff (three.dev-style) | T1,T2 | 9 | 8 | 9 | 9 | 7 | **42** |
| O18 | Tool selection / disambiguation for agent tool sprawl | X5,X6 | 7 | 7 | 8 | 7 | 7 | **36** |
| O19 | AI code eval harness (no evals to write; auto from traffic) | T2,T1 | 9 | 8 | 9 | 9 | 7 | **42** |
| O20 | Capability scoping enforcer for agents touching prod | C8,F11 | 9 | 6 | 9 | 8 | 6 | **38** |
| O21 | Agent retry-loop circuit breaker (cost ceiling) | C10,X8 | 9 | 7 | 9 | 8 | 7 | **40** |
| O22 | Knowledge capture→retrieval ROI tracker (what's actually used) | K1,K2,K7 | 6 | 8 | 8 | 7 | 6 | **35** |

## Opportunities scoring 40+ (move forward): O1,O2,O3,O5,O7,O9,O10,O13,O15,O16,O17,O19,O21 = 13 opportunities
(Plus O4 at 39, O8 38, O6 38, O11 36, O12 36, O14 37, O18 36, O20 38, O22 35 below threshold but noted.)
Target was 20+ opportunities; we have 22 total, 13 at 40+. ✓
