# RISK_REGISTER.md — ProofLoop v1

**Stage:** 2.4 — Risk Register
**Project:** ProofLoop — Reality Verification Layer for AI Systems (codename SilentFail)
**Status:** Defined (frozen). No code yet.
**Depends on:** `stage-2/SPRINT_PLAN.md`, `stage-2/DEPENDENCY_GRAPH.md`

---

## 1. Purpose

This register determines whether the project ships. Each risk has an owner, a trigger, a mitigation (reduce likelihood/impact), and a contingency (what to do if it happens anyway).

---

## 2. Risk Scoring

- **Severity:** Critical / High / Medium / Low / Existential
- **Likelihood:** High / Medium / Low
- **Score** = Severity weight × Likelihood weight (used to prioritize)

| Severity | Weight |
|---|---|
| Existential | 5 |
| Critical | 4 |
| High | 3 |
| Medium | 2 |
| Low | 1 |

| Likelihood | Weight |
|---|---|
| High | 3 |
| Medium | 2 |
| Low | 1 |

---

## 3. Risk Summary

| ID | Risk | Severity | Likelihood | Score | Owner |
|---|---|---|---|---|---|
| R1 | Claim extraction accuracy | Critical | High | 12 | Claim track |
| R2 | Artifact verification failure | High | Medium | 6 | Connector track |
| R3 | Demo reliability | Critical | Medium | 8 | Demo track |
| R4 | LLM cost explosion | Medium | Medium | 4 | Backend track |
| R5 | Scope creep | Critical | High | 12 | Whole team |
| R6 | Becoming LangSmith | Existential | Medium | 10 | Whole team |

---

## 4. Risk Detail

### R1 — Claim Extraction Accuracy

- **Severity:** Critical
- **Likelihood:** High
- **Score:** 12
- **Risk:** LLM misclassifies claims. Example: "Refund approved" interpreted as "Refund issued" — different meaning.
- **Impact:** The entire system becomes unreliable; wrong verdicts destroy trust.
- **Mitigation:**
  - Rules first: regex, templates, JSON-path, schemas.
  - LLM only enriches (never decides the verdict).
  - Explicit `source_span` on every claim.
  - Confidence threshold; low-confidence claims flagged, not silently accepted.
- **Contingency:** Manually curated demo traces with unambiguous claim text.
- **Trigger:** any demo claim misclassified, or confidence < 0.7 on a demo claim.
- **Owner:** Claim track.

---

### R2 — Artifact Verification Failure

- **Severity:** High
- **Likelihood:** Medium
- **Score:** 6
- **Risk:** Stripe API fails; Git state inconsistent; policy parsing bugs.
- **Impact:** Verification impossible for that failure.
- **Mitigation:**
  - Store local snapshots of every artifact.
  - Use cached artifacts for the demo.
  - Connector interface with a fake-artifact test.
  - Policy parser unit tests on v3/v4 docs.
- **Contingency:** Demo artifact repository (local JSON fixtures); never rely on internet.
- **Trigger:** any connector returns non-deterministic or error results during rehearsal.
- **Owner:** Connector track.

---

### R3 — Demo Reliability

- **Severity:** Critical
- **Likelihood:** Medium
- **Score:** 8
- **Risk:** Judge demo crashes; API slow; unexpected output.
- **Impact:** Project loses immediately.
- **Mitigation:**
  - Everything deterministic.
  - Precomputed datasets.
  - Golden-path execution (one scripted path).
  - One-command launch; no manual steps.
  - Rehearse 3× before submission.
- **Contingency:** Recorded demo video + curated screenshots + static outputs.
- **Trigger:** any rehearsal failure, or > 30 s run time.
- **Owner:** Demo track.

---

### R4 — LLM Cost Explosion

- **Severity:** Medium
- **Likelihood:** Medium
- **Score:** 4
- **Risk:** Large traces; high token usage; unexpected bills.
- **Impact:** Cost, latency, possible demo failure.
- **Mitigation:**
  - Small demo traces.
  - Rule-based extraction (LLM is the 20%).
  - Cache LLM responses.
  - Per-run token cap.
- **Contingency:** Local model or mocked LLM outputs (rules-only mode).
- **Trigger:** per-run cost above cap, or LLM latency > 5 s.
- **Owner:** Backend track.

---

### R5 — Scope Creep

- **Severity:** Critical
- **Likelihood:** High
- **Score:** 12
- **Risk:** Adding Slack, Email, Jira, Grafana, database checks, webhooks, auto-fix during build.
- **Impact:** Half-finished product; nothing works end to end.
- **Mitigation:**
  - Scope lock: **only Stripe, Git, Policy** for MVP.
  - Every new idea must pass: *"Does this help compare Claim vs Reality for the 3 demo failures?"* If no → delete.
  - Deferred ideas go to `IDEATE_PHASE.md` expansions, not the build.
- **Contingency:** Revert to the frozen scope; ship the 7-step loop.
- **Trigger:** any new connector, screen, or integration not in the scope lock.
- **Owner:** Whole team (explicit veto).

---

### R6 — Becoming LangSmith

- **Severity:** Existential
- **Likelihood:** Medium
- **Score:** 10
- **Risk:** Team accidentally builds a tracing dashboard instead of reality verification.
- **Impact:** Loses the category; indistinguishable from competitors.
- **Mitigation:**
  - Every feature must answer: *"Does this help compare Claim vs Reality?"* If not → delete.
  - Category Collapse Test on every PR/feature.
  - Repeat the line: "Observability records what the AI said. We check whether reality agrees."
- **Contingency:** Remove any trace-explorer/analytics surface; keep only verification views.
- **Trigger:** any screen that shows traces/analytics without a claim-vs-reality comparison.
- **Owner:** Whole team.

---

## 5. Review Cadence

- **Daily (compressed sprint):** 5-minute risk check — did any trigger fire?
- **Per milestone:** re-score R1–R6; update status.
- **Before submission:** final pass on R3 (demo reliability) and R5 (scope).

---

## 6. Risk Status Log (template)

| Date | Risk | Trigger fired? | Action taken | Status |
|---|---|---|---|---|
| — | — | — | — | — |

---

## 7. Risk Register Exit Checklist

- [x] R1–R6 defined
- [x] Severity, likelihood, score assigned
- [x] Impact + mitigation + contingency per risk
- [x] Triggers defined
- [x] Owners assigned
- [x] Review cadence set
- [x] Status log template provided
