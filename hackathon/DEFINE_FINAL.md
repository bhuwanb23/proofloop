# Define Final — Reality Verification Layer for AI Systems (SilentFail MVP)

**Hackathon:** Hack4TodayOrg LaunchPad Hacks, deadline Dec 4, 2026.
**Phase:** Define Final (pre-System Design). No building yet.

**Verdict:** Define Sprint 1 Pass ✅. "SilentFail" retired as product name → MVP codename only. Product = **Reality Verification Layer for AI Systems**. Category Collapse Test: **PASS** (remove traces/prompts/spans/dashboards → product still works, because it verifies claims against external artifacts).

---

## 1. Verification Sources (MVP: 2–3)

**Pick for MVP: Stripe, Git, Policy Documents.**

- **Stripe:** verify refund/charge/payment claims via `GET /v1/refunds` (by `charge` or `payment_intent`); check `status` (succeeded/failed/canceled/pending) + `amount` match the claim. Artifact = Refund object.
- **Git:** verify file-modification claims via `git diff --stat`, `git show`, commit hash; check the claimed file appears in the changed set with the expected diff. Artifact = diff + commit.
- **Policy Documents:** verify policy-version claims by loading the latest versioned policy doc and comparing against the version the agent referenced. Artifact = versioned policy file (markdown).

**Why these three:** they demo exceptionally well (money, code, policy), all expose clean machine-readable artifacts, and together cover money/code/policy failures. Research confirmed Stripe refunds are retrievable by charge/payment_intent with a `status` field, and git provides `--stat`/`--name-only`/`show` for machine-readable diffs.

**Deferred to v2:** DB rows, email delivery status, webhook outcomes, filesystem stat, arbitrary HTTP.

## 2. Failure Taxonomy (6 types)

Every failure maps into one of these:

1. **Missing Artifact** — claim says X happened; no artifact exists.
2. **Wrong Artifact** — artifact exists but doesn't match the claim (amount/recipient/version).
3. **Stale Artifact** — artifact exists but references an outdated version (policy v3 used when v4 is current).
4. **Partial Completion** — claim says fully done; artifact shows incomplete (partial refund, partial file write).
5. **Policy Mismatch** — action violates a policy document (refund outside allowed window).
6. **State Drift** — claim based on stale state; reality has moved on.

## 3. Detection Engine

**80% rules + 20% LLM.**

- **Rules:** regex/structured claim extraction + deterministic artifact validators (fast, auditable, precise).
- **LLM:** semantic mismatch detection for ambiguous claims, root-cause summarization, suggested-fix generation.
- **Rationale:** pure LLM = hallucination risk and non-auditable; pure rules = brittle and narrow. 80/20 balances buildability and impressiveness for a hackathon, and keeps the core (Claim→Artifact→Verification) deterministic and trustworthy.

## 4. Fix Handoff Scope

**MVP does NOT auto-fix.** It provides:

- **Suggested Fix** (human-readable)
- **Suggested File** (path)
- **Suggested Prompt** (copy-paste for Claude Code / Cursor / Codex)
- **Suggested Patch** (unified diff, preview-only, never auto-applied)

Safer and honest; still high value. Auto-apply deferred to v2.

## 5. Demo Dataset (3 manufactured failures)

- **Failure A — Refund claim mismatch (money):** agent says refund issued; Stripe shows no refund object → **Missing Artifact**.
- **Failure B — Email sent claim mismatch (communication):** agent says email sent; delivery log shows bounce/failure → **Missing Artifact / Partial Completion**. (Simulate with a sent-log file or Resend/Mailgun delivery status.)
- **Failure C — Wrong policy version (policy):** agent used policy v3 refund window (14 days) while v4 says 30 days → **Stale Artifact / Policy Mismatch**.

Three failures, three screenshots, three fixes. Very visual.

## 6. Product Naming

Research: "Trust Infrastructure for AI Agents" is crowded (LayeredTrust, AgentOracle, VeriSwarm, VeriTrust, ReARC, AVP, StellarNexus, AIVM, Agentis). "RealityCheck" taken (BriefCatch legal, Beyond Identity fraud). "ClaimGuard" taken (clevername.net hallucination detector). "Veritas" taken (ChicagoHAI scientific replication).

| Candidate | Availability | Notes |
|---|---|---|
| RealityCheck | Taken | Avoid |
| ClaimGuard | Taken | Avoid |
| Veritas | Taken | Avoid |
| **ProofLoop** | Available ✓ | Memorable; evokes Detect→Understand→Fix→Verify loop |
| TruthLayer | Available ✓ | Clear, but more generic |
| ArtifactIQ | Available ✓ | Descriptive, less catchy |
| VerifyAI | Likely crowded | Generic |

**Recommendation for judges: ProofLoop** (memorable, evokes the loop, available). Backup: **TruthLayer**.

Internal codename remains **SilentFail**. Category label: "Reality Verification Layer for AI Systems".

## 7. MVP Scope Lock

**IN scope (hackathon, ~2 weeks):**
- Ingest agent trace (JSON/OTel-like) + 3 artifact sources (Stripe, Git, Policy).
- Claim extraction (rules + light LLM).
- Verification engine (claim vs artifact → gap type + severity).
- Failure-mode grouping + ranking (severity × blast radius).
- Evidence panel (trace line + artifact + diff).
- Suggested fix (file/line/prompt/patch preview).
- Before/after verification run (failure count drop).
- CLI + minimal web UI (single-page dashboard).
- Demo dataset with 3 manufactured failures.

**OUT of scope (kill list):** observability dashboard, tracing explorer, analytics suite, eval platform, agent framework, generic proxy, multi-tenant billing, 440-check audit, chat-with-traces, auto-fix.

## 8. Demo Script Lock (150s)

0–20s Problem → 20–50s Failure → 50–90s Detection → 90–120s Fix → 120–150s Verification. (As in Define Sprint 1 D5.)

## 9. Technical Assumptions

- Runtime: Python (FastAPI) or Node (Next.js) — decided in System Design. Python + FastAPI + small React frontend is the lean option given the user's LLM-infra background; Next.js full-stack is the alternative.
- LLM: existing provider (OpenAI/Anthropic) via API key; rules-first to minimize cost/latency.
- Storage: SQLite (hackathon) / Postgres (v2). No heavy infra.
- Artifact access: Stripe test mode, local git repo, policy docs as versioned markdown in repo.
- Trace format: simple JSON trace (OTel-like spans) + claim annotation; for demo, a captured trace file.
- No auth/multi-tenancy in MVP.
- Demo must run locally and be reproducible in <5 min setup.

## 10. PRD v1 (summary)

- **Product:** ProofLoop (codename SilentFail) — Reality Verification Layer for AI Systems.
- **Target user:** AI builders / developers running agents in production.
- **Core job:** "When my AI agent completes a task, I want proof it succeeded, so I can trust automations without manually checking every outcome."
- **Core flow:** Ingest trace → extract claims → verify against artifacts → rank failure modes → show evidence → suggest fix → re-run → show before/after.
- **Success metric:** silent failures prevented before customer discovery; failure-rate drop after fix; time-to-detect.
- **Non-goals:** see kill list (§7).
- **MVP scope:** see §7.
- **Demo:** see §8.

## 11. Probability Split (post Define Final)

**Reality Verification Layer (SilentFail MVP) 70% | LaunchGuard AI 25% | CostLens 5%**

## 12. Next

Define Final complete → **System Design → Build**. Do not build yet (pending System Design + user go-ahead). No code written.
