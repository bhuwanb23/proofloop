# Pain Mining — Product Hunt

## Tool / Agent Products
- Treg (OpenRouter for tools, 2,600 APIs): search by task saves time, but when task maps to multiple providers, search doesn't make obvious which is cheaper/more reliable; had to run test calls. (Product Hunt)
- Lovable: fast prototyping, but larger apps become buggy, changes drift/loop, backend complexity still manual, credit-based pricing & support frustrate. Cons: buggy(15), complexity handling(15), expensive(8), limited prompts(6), poor support(5), limited backend(4), limited error handling(2). (Product Hunt)
- EkLine (AI SEO for dev tools): would love to automate updating docs; still needs oversight; not hands-off. (Product Hunt)
- iFixAi (independent auditing of AI agents): focus on evidence; questions about re-audit cadence when model/prompt/tools/permissions change; how much evidence to reproduce. (Product Hunt)
- Gauge (AI visibility tracking): navigational UX rough edges; "Ask Gauge" black box — no data export to run own analysis. (Product Hunt)
- zero.xyz (~14k tools for AI agents): creating accounts/provisioning API keys for every service painful once, nightmare for every new agent; tool selection when agent has access to everything picks wrong thing or chains inefficiently; auth story across users unclear. (Product Hunt)
- three.dev (detect & fix agent failures): evals abandoned by teams; reactive when model acts strangely; agent confidently gives wrong answer, only find out when user tells you. (Product Hunt)
- Product Hunt itself: 1-star reviews — waste of time, spam after signup, opaque vote weighting, missing comments during launches, inconsistent support. (Trustpilot)
- LaunchReadyKit: AI-built apps ship with hidden issues (admin API trusts client role, webhook accepts duplicates, prod callback to localhost, files publicly readable); 440 checks, read-only. (launchreadykit.com, PH-adjacent)
- Preflight (launch security for AI-built SaaS): catches auth, Stripe, API, secrets, data bugs before launch. (preflightio.com)
- LaunchGuard (security for AI-built software): passive audit, 14 areas, score + grade. (launchguard.ai)
- Launch Ready Code: 127 critical issues across 700+ scans; avg Launch Readiness Score 44/100. (launchreadycode.com)
- Ready? Check… Launch!: launch verdict ready/harden-first/rescue/rebuild; Supabase RLS, Stripe, secrets, tests, CI, monitoring, rollback. (readychecklaunch.com)
- ai-saas-guard: launch-risk CLI for AI-built SaaS; missing Stripe webhook sig verify, weak/broad RLS, tenant ownership gaps, unsafe auth metadata, swallowed provider errors, hardcoded success responses, prod mock data, broad GitHub Actions perms, MCP tools with side effects, exposed public env vars. (tiybai.com)

## Key Product Hunt Themes
1. AI-built apps ship insecure/unready; launch-readiness gap is a real, monetized category.
2. Agent failure detection (three.dev) is a real category; evals abandoned; quiet failures.
3. Tool sprawl (zero.xyz, Treg): provisioning + selection + auth across agents.
4. Lovable-type builders: fast proto but buggy/large apps, backend manual, credit pricing pain.
5. Black-box AI features: no data export, no explainability (Gauge).
6. Re-audit cadence & reproducibility unclear (iFixAi).
