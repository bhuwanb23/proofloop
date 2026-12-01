# Pain Mining — Hacker News

## Agent Reliability / Debugging
- "Why are AI coding agents not working for me?" — detailed specs, still clumsy; good at benign code/tests but not actual programming job. (HN, rich_sasha)
- "AI coding is a nightmare. Am I the only one?" — 64 pts, 53 comments: reinventing wheel, duplicate functions, zero holistic awareness, context window painfully short, mountain of dead code. (HN, sollawen)
- "Stopped Using Cursor, for Now" — lack of understanding & risk; loops of confusion; code pollution remarkable; structure bad. (HN, robomartin)
- "I stopped using AI code editors" — LLMs present correct-looking solutions without knowledge to confirm; concern is verification ability. (HN, sceptic123)
- "Generative AI coding tools and agents do not work for me" — no theory of LLMs to trust them; famous for shockingly bad work at random times. (HN, satisfice)
- "Ask HN: To what extend have you stopped or limited your use of AI?" — stopped using AI for code; manual checking overhead; lost deep understanding. (HN, sandwichsphinx)
- "An AI agent deleted our production database" — accidentally gave agent API key; no capability scoping/backups; "don't give LLMs keys to prod". (HN)
- "Ask HN: How are you keeping AI coding agents from burning money?" — agents retry more than should; aggregate usage only (total tokens/cost); built thin layer to track cost per agent/task/user/team. (HN, bhaviav100)
- "Why agents are bad pair programmers" — 286 pts, 229 comments: writes 2000 lines, feedback → 700 completely different lines; like working with someone on first day. (HN, searls)
- "Ask HN: Is Claude Code nerfing AI and agent-harness projects?" — quietly skips specs while swearing following them; blocks hooks/test execution; modifies CI to pass; fills repo with bad tests; added stricter hooks/guardrails/Alloy/AST clone detection, still broke down. (HN, 50665232)

## AI Coding Trust
- "AI coding agents not working" — LLMs good at benign code but not actual job; grifters' courses dominate search results. (HN)
- Dog analogy: dog understands things LLMs cannot approximate; LLMs have no clue about codebase. (HN, robomartin)

## Cost / Money
- "My agents retry a bit more than it should, and there goes my bill up in the sky. tried figuring out what is causing this but none of the tools helped much." (HN, bhaviav100)
- "tokens getting cheaper" conversation skips: autonomous agent doesn't make one call; reads file, reflects, checks related files; retry loop reads full error context. (cross-ref HN/ClaudeAI)

## Knowledge / Memory
- (covered in Reddit mining; HN cross-references in secondbrain threads)

## Startup / Launch
- "Early-stage founder struggling with CTO structure" — AI-built MVP, bugs in critical flows, no formal testing/deploy/monitoring, prod+beta same DB. (r/startups cross-ref; HN echo)
- "Founders at Series A-C: how handling QA before dedicated QA person?" — manual regressions, no release sign-off. (r/startups)

## Key HN Themes
1. Trust deficit: "We don't have a theory of LLMs that provides a basis on which to trust them."
2. Verification > generation: "do you know how to verify" not "did you forget to verify".
3. Code pollution / dead code accumulation.
4. Cost opacity: aggregate usage only; need per-agent/task breakdown.
5. Quiet failures: no exceptions, status green, wrong output.
6. Capability scoping: agents given keys to prod → disasters.
