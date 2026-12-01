# Candidate Product Directions (5)

## Direction A — "SilentFail": AI Agent Silent-Failure Detector
- **One-liner:** "Your AI agent finished green. Here's what it actually got wrong."
- **Core feature:** Proxy/score live agent traffic, group issues into named failure modes ranked by severity, with evidence; hand fix to coding agent.
- **Cluster:** C1 (Silent Failure) + C10 (Launch Readiness adjacent)
- **Target user:** AI builders / devs running agents in prod.
- **Demo (2 min):** Show agent saying refund in 14 days vs policy 30 → becomes failure mode "Wrong refund window" with count & evidence → coding agent fixes → before/after drop.
- **Strengths:** Highest opportunity score (43); clear user; measurable before/after; aligns with three.dev validation but can differentiate (repo-aware / local / cost attribution).
- **Risks:** three.dev already ships this; must differentiate sharply (e.g., cost attribution + offline repo audit).

## Direction B — "CostLens": Per-Agent Cost Attribution & Leak Detector
- **One-liner:** "See exactly which agent, task, and tool call burned your money."
- **Core feature:** Thin layer tracking cost per agent/task/user/team; retry-loop circuit breaker; leak detection via per-agent call counts.
- **Cluster:** C2 (Cost Opacity)
- **Target user:** Devs/teams running multi-agent setups (Claude Code, Cursor, Agno).
- **Demo (2 min):** $47 surprise bill → breakdown shows retry loop on step 4 → circuit breaker caps at $5 → next run $1.20.
- **Strengths:** Very concrete, measurable, painful, judges relate (everyone has a surprise bill story).
- **Risks:** Could be seen as "just logging"; needs sharp UX and a real before/after.

## Direction C — "LaunchGuard AI": AI-Built App Launch Readiness Auditor
- **One-liner:** "Know if your AI-built app is safe to launch — before users arrive."
- **Core feature:** Repo-aware audit (RLS, secrets, webhook sigs, tenant gaps, env vars, CI) → launch verdict (ready/harden/rescue/rebuild) + fix handoff prompts.
- **Cluster:** C6 (Launch Readiness)
- **Target user:** Solo founders shipping AI-built apps (Lovable/Bolt/Cursor).
- **Demo (2 min):** Scan a Lovable app → finds anonymous RLS read, localhost callback, duplicate webhook → verdict "Harden First" → copy-paste fix prompts.
- **Strengths:** Monetized category validates demand; very demoable; clear before/after; judges (devs) instantly get it.
- **Risks:** Crowded (LaunchReadyKit, Preflight, ai-saas-guard); must pick ONE sharp check to own, not 440.

## Direction D — "MemValid": Temporal Memory for AI Agents
- **One-liner:** "AI memory that knows what's true *now*, not what was true 6 months ago."
- **Core feature:** Facts with temporal validity/versioning/supersede logic; tiered lifecycles; retrieval at moment of need.
- **Cluster:** C8 (AI Memory)
- **Target user:** AI builders / knowledge workers.
- **Demo (2 min):** Agent retrieves client rate → shows 3 versions → picks current (supersede logic) → correct answer vs. stale.
- **Strengths:** Strong technical depth; aligns with Chronos-style interest; novel.
- **Risks:** Harder to demo impact in 2 min; memory infra is heavy; judges may not feel pain as instantly.

## Direction E — "ActionProof": Irreversible-Action Verification for Agents
- **One-liner:** "Every agent action leaves proof — or the agent stops and asks."
- **Core feature:** Artifact-based "done" verification; every irreversible step leaves confirmation/receipt; agent reads back before retry; safe default = do nothing.
- **Cluster:** C3 (Action Verification)
- **Target user:** AI builders running agents with side effects (booking, payments, emails).
- **Demo (2 min):** Agent books twice (duplicate) vs. with ActionProof → detects no artifact → stops & asks → no duplicate.
- **Strengths:** Very concrete, high-severity pain; clear before/after.
- **Risks:** Narrower audience; overlaps with silent-failure detection.

## Selection Criteria (Hackathon Fit)
Pick ONE sharply focused product with ONE killer feature, explainable in one sentence, demoable in 2 min, buildable in 2 weeks.
- All 5 are viable; need Hackathon Fit Scoring to pick top 3.
