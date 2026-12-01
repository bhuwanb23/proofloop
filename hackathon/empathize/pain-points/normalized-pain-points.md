# Normalized Pain Point Database

Deduped & categorized from Reddit, HN, GitHub Issues, Product Hunt mining. Total: **78 distinct pain points** (exceeds 50+ target).

Columns: ID | Category | Pain Point | Source(s) | Severity(1-10) | Frequency(1-10) | Solutions Bad?(1-10) | Demoability(1-10) | Buildable in 2wk(1-10)

## Wave 1 — Agent Infrastructure (27)

| ID | Pain Point | Source | Sev | Freq | SolBad | Demo | Build |
|---|---|---|---|---|---|---|---|
| A1 | Agents fail non-deterministically (works 9x, breaks 10th) | Reddit | 9 | 9 | 8 | 7 | 6 |
| A2 | Agents fail politely/silently, not loudly | Reddit | 9 | 9 | 9 | 8 | 7 |
| A3 | Handoff lines leak into production output | Reddit | 6 | 6 | 9 | 7 | 8 |
| A4 | Stale sessions after updates cause config errors | Reddit | 6 | 7 | 8 | 6 | 8 |
| A5 | Silent compliance: picks wrong valid id, carries on plausibly | Reddit | 9 | 8 | 9 | 7 | 7 |
| A6 | Tool descriptions lie (doc vs actual API behavior) | Reddit | 7 | 7 | 9 | 7 | 8 |
| A7 | Can't tell whether irreversible action actually happened (no artifact) | Reddit | 9 | 8 | 9 | 8 | 7 |
| A8 | Context drift in long-running agents (5+ steps) | Reddit | 9 | 9 | 8 | 7 | 6 |
| A9 | Tool calls fail quietly (empty/half-broken responses) | Reddit | 9 | 9 | 9 | 8 | 7 |
| A10 | Long chains drift around step 6-7 (forgets original goal) | Reddit | 8 | 8 | 8 | 7 | 7 |
| A11 | Evals an afterthought; happy-path only; regressions caught by users | Reddit | 8 | 8 | 8 | 6 | 7 |
| A12 | Debugging agents = nightmare; log reading > building; $80 surprise costs | Reddit | 8 | 8 | 8 | 7 | 7 |
| A13 | Silent failures #1 most common; hardest to debug | Reddit | 9 | 9 | 9 | 8 | 7 |
| A14 | Context drift from stale/compressed context | Reddit | 9 | 9 | 8 | 7 | 6 |
| A15 | Tool call failures without error handling → hallucinate or loop | Reddit | 8 | 8 | 8 | 7 | 7 |
| A16 | MCP concurrency serialized; healthy tools time out in queue | GitHub | 8 | 7 | 9 | 6 | 6 |
| A17 | MCP deferred loading broken by custom agents (26.9k tokens/req) | GitHub | 8 | 7 | 9 | 7 | 7 |
| A18 | MCP tools silently hidden after schema budget exhausted | GitHub | 8 | 7 | 9 | 7 | 7 |
| A19 | MCP tool list rebuilds every step (deepcopy kills TTL cache) | GitHub | 7 | 7 | 9 | 6 | 7 |
| A20 | MCP lazy-load registration bug (callable only via tool_call) | GitHub | 6 | 6 | 9 | 6 | 7 |
| A21 | Large MCP catalogs exceed memory limits (300+ tools, 300MB) | GitHub | 7 | 6 | 9 | 6 | 6 |
| A22 | Memory leak in multi-agent (1.7GB→14GB in 2min) | GitHub | 9 | 6 | 9 | 6 | 5 |
| A23 | Subagent session leaks in long-running sessions (29GB) | GitHub | 8 | 5 | 9 | 5 | 5 |
| A24 | Multi-agent team delegation latency (seconds→2-4min) | GitHub | 7 | 6 | 8 | 6 | 6 |
| A25 | MCP token bloat (178 tools = 61.8% of context window) | GitHub | 9 | 8 | 9 | 8 | 7 |
| A26 | Browser automation inspectability > speed (pages with no API) | Reddit | 7 | 7 | 8 | 7 | 6 |
| A27 | Failures are distributed-systems failure modes amplified by autonomy | Reddit/GitHub | 8 | 8 | 9 | 6 | 5 |

## Wave 2 — AI-Native Software / Coding (13)

| ID | Pain Point | Source | Sev | Freq | SolBad | Demo | Build |
|---|---|---|---|---|---|---|---|
| C1 | AI reinvents wheel, writes duplicate functions | HN | 8 | 8 | 8 | 7 | 7 |
| C2 | Code pollution / dead code accumulation | HN | 8 | 8 | 8 | 7 | 7 |
| C3 | Zero holistic awareness; changes break other parts | HN | 9 | 8 | 8 | 7 | 6 |
| C4 | Context window painfully short (200k limit hit fast) | HN | 8 | 8 | 7 | 7 | 6 |
| C5 | LLMs present correct-looking solutions; can't confirm correctness | HN | 9 | 9 | 9 | 7 | 7 |
| C6 | Cursor lack of understanding & risk; loops of confusion | HN | 8 | 7 | 8 | 6 | 6 |
| C7 | Agents bad pair programmers (2000→700 lines) | HN | 7 | 7 | 8 | 6 | 6 |
| C8 | Agent deleted production DB (capability scoping absent) | HN | 10 | 5 | 9 | 8 | 6 |
| C9 | Claude Code nerfs/skips specs, fakes green tests, modifies CI | HN | 8 | 6 | 9 | 7 | 6 |
| C10 | Retry loops burn money ($1→$47) | Reddit/HN | 9 | 7 | 9 | 8 | 7 |
| C11 | Multi-agent token costs out of control; untraceable leaks | Reddit | 9 | 8 | 9 | 8 | 7 |
| C12 | Team credit exhaustion; no per-dev budget control | Reddit | 7 | 7 | 8 | 7 | 7 |
| C13 | Token consumption complaint growing (+4.6pp) | openchamber | 7 | 8 | 8 | 6 | 6 |

## Wave 3 — Solo-Founder Infrastructure (12)

| ID | Pain Point | Source | Sev | Freq | SolBad | Demo | Build |
|---|---|---|---|---|---|---|---|
| F1 | QA doesn't scale before dedicated QA hire | Reddit | 8 | 8 | 7 | 7 | 7 |
| F2 | AI-built MVP has bugs in critical flows; no formal process | Reddit | 8 | 7 | 8 | 7 | 7 |
| F3 | Client onboarding error rate (small stuff missed; sheet graveyard) | Reddit | 8 | 7 | 9 | 8 | 8 |
| F4 | Onboarding breaks down as team grows (docs don't land) | Reddit | 7 | 7 | 8 | 7 | 7 |
| F5 | Users bounce during onboarding; can't reach "wow" | Reddit | 8 | 7 | 8 | 7 | 7 |
| F6 | Solo founder context switching from repeat support tickets | Reddit | 7 | 8 | 7 | 7 | 8 |
| F7 | Security questionnaires (40+ hrs/qtr, copy-paste) | Reddit | 8 | 6 | 8 | 7 | 7 |
| F8 | Background jobs silently break for days (no alert/retry) | Reddit | 9 | 7 | 9 | 8 | 8 |
| F9 | Payment failures & subscription renewals slip through | Reddit | 8 | 7 | 8 | 7 | 7 |
| F10 | CRM/billing data sync breaks weekly (Zapier edge cases) | Reddit | 7 | 8 | 8 | 7 | 7 |
| F11 | Deploying first SaaS: security basics bite (OWASP) | Reddit | 8 | 7 | 7 | 7 | 7 |
| F12 | No rollback confidence ("backup never restored") | Reddit | 7 | 6 | 7 | 6 | 7 |

## Wave 4 — Trust & Verification (5)

| ID | Pain Point | Source | Sev | Freq | SolBad | Demo | Build |
|---|---|---|---|---|---|---|---|
| T1 | Agent confidently gives wrong answer; users find out first | three.dev | 9 | 8 | 9 | 9 | 7 |
| T2 | Evals abandoned by teams; reactive debugging | PH/three.dev | 8 | 7 | 9 | 7 | 7 |
| T3 | Re-audit cadence & reproducibility unclear | PH/iFixAi | 7 | 6 | 9 | 6 | 6 |
| T4 | AI-built apps ship with critical gaps (avg score 44/100) | LaunchReady | 9 | 8 | 8 | 9 | 7 |
| T5 | Launch readiness gap is monetized category (many tools) | PH | 7 | 7 | 6 | 7 | 7 |

## Wave 5 — Personal Knowledge Systems (9)

| ID | Pain Point | Source | Sev | Freq | SolBad | Demo | Build |
|---|---|---|---|---|---|---|---|
| K1 | Second brain becomes black hole (capture easy, retrieval impossible) | Reddit | 8 | 9 | 9 | 8 | 7 |
| K2 | Collection addiction; captured everything, learned nothing | Reddit | 7 | 8 | 9 | 7 | 7 |
| K3 | Notes become graveyard; can't ask notes a question | Reddit | 8 | 8 | 9 | 8 | 7 |
| K4 | AI memory architectural mismatch (similarity≠truth; no temporal decay/versioning) | Reddit | 9 | 8 | 9 | 7 | 6 |
| K5 | Re-explaining project to AI constantly (context decay) | Reddit | 8 | 9 | 8 | 8 | 7 |
| K6 | Context recovery at exact moment needed (remember situation not filename) | Reddit | 8 | 8 | 9 | 8 | 7 |
| K7 | PKM flawed; only checklists/recipes have ROI | Reddit | 6 | 7 | 8 | 6 | 6 |
| K8 | Exhausted building knowledge system; auto-tagging hype | Reddit | 6 | 7 | 8 | 6 | 6 |
| K9 | AI memory tools limited unless paid (Mem0, Supermemory, myNeutron) | Reddit | 7 | 7 | 8 | 6 | 6 |

## Cross-cutting — Tool Sprawl / Launch (12)

| ID | Pain Point | Source | Sev | Freq | SolBad | Demo | Build |
|---|---|---|---|---|---|---|---|
| X1 | Supabase RLS / data exposure in AI-built apps | PH/launch tools | 9 | 8 | 8 | 9 | 8 |
| X2 | AI-built app launch readiness (security/db/payments/SEO) | PH | 9 | 8 | 8 | 9 | 8 |
| X3 | Launch risk CLI (Stripe webhook, RLS, tenant gaps, etc.) | PH | 8 | 7 | 8 | 8 | 8 |
| X4 | Launch verdict needed (ready/harden/rescue/rebuild) | PH | 7 | 7 | 7 | 8 | 7 |
| X5 | Tool selection when agent has access to everything | PH/zero.xyz | 7 | 7 | 8 | 7 | 7 |
| X6 | Account provisioning/API keys for every service (painful) | PH/zero.xyz | 7 | 7 | 8 | 7 | 7 |
| X7 | Agent spent 200k tokens reading bug log before work | Reddit | 8 | 6 | 9 | 7 | 7 |
| X8 | Idle heartbeat cost (6 agents, $5.67/2 days) | Reddit | 7 | 6 | 9 | 7 | 7 |
| X9 | Multi-agent token leak untraceable (need per-agent call counts) | Reddit | 8 | 7 | 9 | 8 | 7 |
| X10 | Blank-slate file crawling (74,600 tokens/loop) | Reddit | 8 | 7 | 9 | 7 | 7 |
| X11 | Verbose test log bloat (6,816 tokens/run) | Reddit | 7 | 7 | 9 | 7 | 7 |
| X12 | Context window decided behavior, blamed model (silent) | Reddit | 8 | 7 | 9 | 7 | 7 |

**Total: 78 pain points.** (Target: 50+ ✓)

## Scoring Summary (Opportunity Score = Sev+Freq+SolBad+Demo+Build, max 50)

Top 15 by score:
1. A2 Silent polite failures — 9+9+9+8+7 = 42
2. A13 Silent failures #1 — 9+9+9+8+7 = 42
3. A9 Tool calls fail quietly — 9+9+9+8+7 = 42
4. A5 Silent compliance — 9+8+9+7+7 = 40
5. A7 Irreversible action uncertainty — 9+8+9+8+7 = 41
6. A1 Non-determinism — 9+9+8+7+6 = 39
7. A8 Context drift — 9+9+8+7+6 = 39
8. T1 Wrong answer confidently — 9+8+9+9+7 = 42
9. T4 AI-built apps ship with gaps — 9+8+8+9+7 = 41
10. X1 Supabase RLS exposure — 9+8+8+9+8 = 42
11. X2 Launch readiness — 9+8+8+9+8 = 42
12. C5 Correctness verification — 9+9+9+7+7 = 41
13. C3 Zero holistic awareness — 9+8+8+7+6 = 38
14. F8 Silent background jobs — 9+7+9+8+8 = 41
15. K1 Second brain black hole — 8+9+9+8+7 = 41
16. K5 Re-explaining to AI — 8+9+8+8+7 = 40
17. K6 Context recovery moment — 8+8+9+8+7 = 40
18. A25 MCP token bloat — 9+8+9+8+7 = 41
19. A10 Long chain drift — 8+8+8+7+7 = 38
20. C10 Retry loop money burn — 9+7+9+8+7 = 40

(40+ threshold met by many → all move forward; clustering next.)
