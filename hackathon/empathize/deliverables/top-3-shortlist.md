# Top 3 Shortlisted Ideas

## 1. SilentFail — "Your AI agent finished green. Here's what it actually got wrong."
- **Cluster:** Silent Failure Detection (C1)
- **Opportunity Score:** 43 (highest)
- **Hackathon Fit:** 27/30
- **Target user:** AI builders / devs running agents in prod
- **Killer feature:** Auto-discovers silent failures from live agent traffic, groups into named failure modes ranked by severity, with evidence, and hands the fix to your coding agent. No evals to write.
- **Demo (2 min):** Agent promises refund in 14 days vs policy 30 → becomes failure mode "Wrong refund window" (386 of 8,124) → coding agent fixes → drops to 16 of 8,029.
- **Differentiation vs three.dev:** repo-aware + cost attribution per failure mode + works offline on a captured trace (no proxy required for hackathon MVP).
- **Fold-in features:** cost attribution (B), action verification (E).

## 2. LaunchGuard AI — "Know if your AI-built app is safe to launch — before users arrive."
- **Cluster:** AI-Built App Launch Readiness (C6)
- **Opportunity Score:** 42
- **Hackathon Fit:** 27/30
- **Target user:** Solo founders shipping AI-built apps (Lovable/Bolt/Cursor)
- **Killer feature:** One command scans repo → finds RLS exposure, secrets, webhook sig gaps, tenant gaps → launch verdict (ready/harden/rescue/rebuild) + copy-paste fix prompts.
- **Demo (2 min):** Scan a Lovable app → finds anonymous RLS read, localhost callback, duplicate webhook → verdict "Harden First" → fix prompts.
- **Differentiation:** Pick ONE sharp check to own (e.g., Supabase RLS + secrets) rather than 440 checks; verdict model is the story.

## 3. CostLens — "See exactly which agent, task, and tool call burned your money."
- **Cluster:** Cost Opacity & Leak Detection (C2)
- **Opportunity Score:** 41
- **Hackathon Fit:** 26/30
- **Target user:** Devs/teams running multi-agent setups
- **Killer feature:** Per-agent/per-task/per-tool-call cost attribution + retry-loop circuit breaker with a hard $ cap.
- **Demo (2 min):** $47 surprise bill → breakdown shows retry loop on step 4 → cap at $5 → next run $1.20.
- **Differentiation:** Universal pain (everyone has a surprise-bill story); concrete before/after numbers.

## Final Recommendation
**Go with SilentFail (Direction A)** as the primary submission:
- Highest single pain score (43), universal among judges (who are AI builders).
- Measurable before/after demo (failure rate drop) — judges love numbers.
- Folds in cost attribution + action verification as features → breadth without scope creep.
- 2-week buildable as a focused MVP (proxy/score + clustering + fix handoff).
- Explainable in one sentence: "Developers run agents → our system finds silent failures in 30 seconds."

If build risk is a concern, fall back to **LaunchGuard AI (C)** — highest buildability, clearest checks, lowest technical risk.
