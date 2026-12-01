# Ideate Phase — ProofLoop (codename SilentFail)

**Hackathon:** Hack4TodayOrg LaunchPad Hacks, deadline Dec 4, 2026.
**Phase:** Ideate (post-System Design). No code written yet.

**Product:** ProofLoop — Reality Verification Layer for AI Systems.
**Core job:** "When my AI agent completes a task, I want proof it succeeded, so I can trust automations without manually checking every outcome."

**Ideation goal:** Expand the solution space around the locked thesis (Claim → Artifact → Verification) before committing to the final feature set, while staying inside the MVP kill list.

---

## 1. Ideation Framing

**How Might We (HMW) questions:**

- HMW make an agent's "done" statement verifiable in one click?
- HMW detect a silent failure without handcrafted evals?
- HMW turn a mismatch into a fix a coding agent can apply?
- HMW prove reality changed without trusting the system that recorded it?
- HMW rank failures so a dev fixes the worst one first?
- HMW re-verify after a fix without re-running the whole pipeline?
- HMW make the verification loop feel like a superpower, not a chore?
- HMW keep the verification core honest (deterministic) while the UX feels magical?

**Constraint (from kill list):** no observability dashboard, no tracing explorer, no analytics suite, no eval platform, no agent framework, no generic proxy, no auto-fix in MVP. Everything ideated must map to Claim → Artifact → Verification → Fix suggestion.

---

## 2. Core Ideation (MVP-aligned features)

Brainstormed from the locked thesis. Each maps to a schema field or component.

| # | Idea | Maps to | Effort | Impact |
|---|---|---|---|---|
| I1 | Auto-extract claims from trace spans (rules-first) | Claim Extractor | Low | High |
| I2 | One-click "verify this claim" against Stripe/Git/Policy | Verification Engine | Low | High |
| I3 | Failure mode cards: name, count, severity, evidence | Failure Classifier + UI | Low | High |
| I4 | Evidence panel: trace line + artifact + diff side-by-side | UI | Medium | High |
| I5 | Suggested fix as copy-paste prompt for coding agent | Fix Generator | Low | High |
| I6 | Before/after re-verification run with count drop | Verification Engine | Medium | High |
| I7 | Severity × blast radius ranking | Severity Engine | Low | Medium |
| I8 | Patch preview (unified diff, apply manually) | Fix Generator | Medium | Medium |
| I9 | Claim confidence score (how sure the agent was) | Claim | Low | Medium |
| I10 | Artifact freshness timestamp (when reality was last checked) | Artifact | Low | Medium |

**Selected for MVP (Build Order steps 1–9):** I1, I2, I3, I4, I5, I6, I7, I10. I8 and I9 deferred (nice-to-have if time).

---

## 3. Expansion Ideation (v2 / post-hackathon)

Ideas that extend the thesis but are out of MVP scope. Captured for roadmap, not for the hackathon.

| # | Idea | Why deferred |
|---|---|---|
| E1 | Auto-apply suggested patch via coding agent (MCP) | Risky; MVP ships suggested-only |
| E2 | Email delivery verification (Resend/Mailgun status) | Third integration; keep to 3 |
| E3 | DB row / webhook outcome verification | v2 artifact sources |
| E4 | Filesystem stat verification | v2 |
| E5 | Slack/Jira/Salesforce connectors | Explicitly killed (risk register) |
| E6 | Historical trend of failure modes over time | Analytics suite (killed) |
| E7 | Team dashboards / multi-user | Multi-tenancy (killed) |
| E8 | Billing/usage attribution per failure | CostLens territory; fold-in later |
| E9 | Policy authoring UI (edit policy in-app) | Out of scope |
| E10 | Agent-side SDK (instrument agents to emit claims) | v2 (MVP ingests captured traces) |
| E11 | CI gate: fail build if silent failure detected | v2 (great for Devpost "future") |
| E12 | Public shareable failure report (link) | v2 |

---

## 4. Alternative Approaches Ideated

Different ways to deliver the same thesis; considered and rejected/deferred.

| Approach | Verdict | Reason |
|---|---|---|
| A. Proxy all agent traffic and verify inline | Rejected for MVP | Heavy infra; MVP ingests captured traces (no proxy required) |
| B. Handcrafted eval suite (traditional) | Rejected | That's LangSmith; our wedge is "no evals to write" |
| C. LLM-only verification (semantic) | Rejected | Hallucination risk; violates deterministic invariant |
| D. Rules-only verification | Partial | Used as 80% base; LLM adds coverage/UX |
| E. Agent-side instrumentation SDK | Deferred (v2) | MVP accepts captured traces; SDK later |
| F. Browser-extension capture | Rejected | Out of scope; traces are JSON |

---

## 5. Wild Ideas (Moonshots)

Captured for inspiration; not committed.

- **W1 "Truth Badge"** — every agent run gets a verifiable proof badge (cryptographic) that reality matched. Shareable in PRs/Slack.
- **W2 "Reality Diff"** — like git diff, but between what the agent claimed and what the world shows. A new primitive.
- **W3 "Failure Replay"** — replay a failed claim + artifact in a sandbox to reproduce the mismatch.
- **W4 "Policy as Code"** — policy docs become executable rules the verification engine runs.
- **W5 "Claim Marketplace"** — reusable claim extractors per domain (support, billing, onboarding).
- **W6 "Agent Trust Score"** — per-agent reliability score over time (needs analytics; v2).

---

## 6. Idea Clusters

Grouping ideated features into coherent bundles.

| Cluster | Ideas | Theme |
|---|---|---|
| **C-Verify** (core) | I1, I2, I3, I7 | Detect + rank mismatches |
| **C-Evidence** | I4, I10 | Show proof |
| **C-Fix** | I5, I8 | Hand off to coding agent |
| **C-Loop** | I6 | Re-verify after fix |
| **C-Trust** (moonshot) | W1, W2, W6 | Trust as a primitive |

MVP ships C-Verify + C-Evidence + C-Fix + C-Loop. C-Trust is the vision for the pitch.

---

## 7. Prioritization (Impact vs Effort)

- **Do now (MVP, high impact / low effort):** I1, I2, I3, I5, I7, I10.
- **Do if time (medium effort / high impact):** I4, I6, I8, I9.
- **Do later (v2):** E1–E12.
- **Pitch only (moonshots):** W1–W6.

---

## 8. Ideation Output Summary

- **Core MVP features selected:** 8 (I1, I2, I3, I4, I5, I6, I7, I10) — aligned with Build Order.
- **Expansion ideas captured:** 12 (E1–E12) for v2 roadmap.
- **Alternative approaches evaluated:** 6 (A–F); A/C rejected, D adopted as 80/20, E/F deferred.
- **Moonshots captured:** 6 (W1–W6) for pitch vision.
- **Idea clusters:** 5 (C-Verify, C-Evidence, C-Fix, C-Loop, C-Trust).

**No scope creep introduced:** all MVP selections are already in System Design v1 Build Order and MVP Scope Lock. Kill list respected.

---

## 9. Next

Ideate phase complete → **Build** (follow Build Order in SYSTEM_DESIGN_V1.md). Do not build yet pending user go-ahead. No code written.
