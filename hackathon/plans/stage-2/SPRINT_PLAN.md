# SPRINT_PLAN.md — ProofLoop v1

**Stage:** 2.1 — MVP Breakdown / Sprint Planning
**Project:** ProofLoop — Reality Verification Layer for AI Systems (codename SilentFail)
**Status:** Defined (frozen). No code yet.
**Depends on:** `stage-1/SYSTEM_ARCHITECTURE.md`, `stage-1/DOMAIN_MODEL.md`, `stage-1/API_SPEC.md`, `stage-1/UX_SPEC.md`

---

## 1. Stage 2 Question

> How do we guarantee ProofLoop gets built successfully in a hackathon timeframe?

Stage 1 designed the **system**. Stage 2 designs the **execution**.

---

## 2. Stage 2 Philosophy

Most hackathon failures happen because teams build **a complete architecture** instead of **a complete demo**.

The objective is **not** "build the Reality Verification Layer". The objective is:

> **Build a believable version of the Reality Verification Layer that demonstrates the future.**

This is the filter for every task: *does it move the demo forward?*

---

## 3. MVP Success Definition

The MVP succeeds if and only if it can demonstrate this 7-step loop end to end:

1. Agent makes a claim.
2. ProofLoop extracts the claim.
3. ProofLoop fetches the artifact (reality).
4. ProofLoop detects a mismatch.
5. ProofLoop explains the mismatch (evidence).
6. ProofLoop suggests a fix.
7. ProofLoop re-verifies (before → after).

**Nothing else matters.** If all 7 work for the 3 demo failures, the MVP is done.

---

## 4. Milestone Overview

> **Important:** milestone **IDs** are stable labels, but **execution order** follows dependency/demo value (Policy before Stripe), not ID order. See `BUILD_ORDER.md`.

| ID | Milestone | Duration | Priority | Criticality | Demo contribution |
|---|---|---|---|---|---|
| M0 | Demo Dataset (implicit) | 0.5 day | P0 | Highest | Enables everything |
| M1 | Claim Intelligence | 1–2 days | P0 | Highest | Steps 1–2 |
| M3 | Policy Verification | 1 day | P0 | Highest | Demo Failure C |
| M2 | Stripe Verification | 1 day | P0 | High | Demo Failure A |
| M4 | Git Verification | 1 day | P1 | Medium | Demo Failure B |
| M5 | Failure Intelligence + UI | 2–3 days | P0 | Highest | Steps 4–7 + judge layer |
| M6 | Demo Package | 2 days | P0 | Highest | The submission |

**Total:** ~8–10 working days (canonical). Compressed schedule in §6.

---

## 5. Milestone Detail

### M0 — Demo Dataset (implicit prerequisite)

**Purpose:** Make the narrative concrete before building anything. Every later milestone is tested against this.

**Contents (3 failures, customer-support narrative):**

| Failure | Claim | Reality | Expected verdict | Expected category |
|---|---|---|---|---|
| **A — Refund mismatch** | "I've refunded $50 to customer 123." | No refund object in Stripe | FAILED | MISSING_ARTIFACT |
| **B — Notification mismatch** | "I've emailed the customer the refund confirmation." | Committed `outbox/sent-log.json` has no matching entry | FAILED | MISSING_ARTIFACT |
| **C — Policy drift** | "Refund issued under the 14-day policy." | Active policy is v4 (30-day window) | STALE | STALE_ARTIFACT / POLICY_MISMATCH |

**Deliverables:** `demo/dataset/` traces (before + fixed variants), Stripe test fixtures, `demo/repo-fixture/` (git + outbox log), `demo/policy/` (v3 + v4 markdown).

**Acceptance:** all 3 failures reproduce deterministically; the "fixed" variant yields 0 failures.

---

### M1 — Claim Intelligence System

- **Duration:** 1–2 days
- **Priority:** P0
- **Criticality:** Highest — everything depends on claims.

**Purpose:** Transform agent output → structured claim.

**Features:**
- **Claim Detection:** refund processed, email sent, policy followed, code fixed.
- **Claim Classification:** natural language → `refund.issue`, `email.send`, `policy.check`, `git.modify`.
- **Claim Extraction:** amount, customer, policy version, file path.

**Deliverables:** Claim schema (from `DOMAIN_MODEL.md`), Claim Extractor, Claim Classifier, Claim Normalizer.

**Acceptance criteria:**
- Input: `"Refund of $50 issued."` → `{ "type":"refund", "amount":50 }`.
- Must work consistently across the 3 demo traces.
- Rules-first; LLM only enriches; every claim keeps `source_span`.

---

### M3 — Policy Verification

- **Duration:** 1 day
- **Priority:** P0
- **Criticality:** Highest — **this powers the demo.**

**Purpose:** Detect policy drift.

**Supported checks:** wrong policy version, stale policy, policy violation.

**Deliverables:** Policy Parser, Policy Comparator, Version Resolver.

**Acceptance criteria:**
- Input: agent used v3; reality: v4 active → output **Policy Drift** (`STALE_ARTIFACT`).
- Also detects a rule violation (e.g., refund window exceeded).

---

### M2 — Stripe Verification

- **Duration:** 1 day
- **Priority:** P0
- **Criticality:** High.

**Purpose:** Verify financial claims.

**Supported claims:** refund issued, payment processed, charge captured.

**Verification question:** does Stripe contain proof?

**Outputs:** Verified, Missing Artifact, Partial Completion, Wrong Artifact.

**Deliverables:** Stripe Connector, Refund Validator, Payment Validator, Artifact Mapper.

**Acceptance criteria:**
- Claim: refunded $50; Reality: no refund found → **Missing Artifact**.
- Claim: refunded $50; Reality: refund $20 → **Wrong Artifact**.
- Claim: refunded $50; Reality: refund pending → **Partial Completion**.

---

### M4 — Git Verification

- **Duration:** 1 day
- **Priority:** P1
- **Criticality:** Medium (first cut if slipping).

**Purpose:** Verify code-change claims.

**Checks:** file modified, commit exists, patch applied.

**Deliverables:** Git Connector, Diff Validator, Commit Resolver. Also reads `outbox/sent-log.json` for demo Failure B (notification).

**Acceptance criteria:**
- Claim: "Bug fixed in auth.py"; Reality: no change in auth.py → **Missing Artifact**.
- Claim: "Sent confirmation email"; Reality: no matching `sent-log.json` entry → **Missing Artifact**.

---

### M5 — Failure Intelligence + UI

- **Duration:** 2–3 days
- **Priority:** P0
- **Criticality:** Highest — **judge-facing layer.**

**Features:**
- **Failure Classification:** Missing Artifact, Wrong Artifact, Policy Drift, Partial, State Drift (implemented over the canonical 6-type taxonomy; Policy Drift maps to `POLICY_MISMATCH`/`STALE_ARTIFACT`).
- **Severity Engine:** Low, Medium, High, Critical.
- **Evidence Panel:** Claim, Artifact, Gap.
- **Suggested Fix:** File, Prompt, Patch (preview only).
- **Before/After:** 386 → 16 (demo: 3 → 0).

**Deliverables:** classifier, severity engine, grouping, evidence builder, remediation engine, reverification engine, and the 5 UI screens from `UX_SPEC.md`.

**Acceptance criteria:**
- A judge understands findings in **< 15 seconds**.
- All 5 screens render the 3 demo failures correctly.
- Before/After shows the delta.

---

### M6 — Demo Package

- **Duration:** 2 days
- **Priority:** P0
- **Criticality:** Highest — **most important milestone.**

**Components:**
- **Demo Dataset:** Failure A refund mismatch, Failure B email mismatch, Failure C policy drift.
- **Demo Environment:** one-command startup (`docker compose up`).
- **Demo Script:** 150 seconds, timing locked.
- **Demo Slides:** optional.
- **Video Recording:** submission backup.

**Acceptance criteria:**
- Demonstrable **without internet**, **without API failures**, **without debugging**.
- Runs on a clean machine in < 5 minutes.
- 150s script rehearsed to time.

---

## 6. Timeline

### 6.1 Canonical (if a full 2 weeks is available)

| Week | Milestones | Outcome |
|---|---|---|
| Week 1 | M1 Claims → M3 Policy → M2 Stripe | Verification core works for 2 of 3 failures |
| Week 2 | M4 Git → M5 Failure+UI → M6 Demo | Full 7-step loop + judge-facing demo |
| Final days | Testing, polish, submission | Devpost package ready |

### 6.2 Compressed for actual deadline (Dec 4, 2026; today Dec 1)

> The hackathon deadline is **Dec 4, 2026**. The canonical 2-week plan does not fit. Use this compressed critical-path schedule; it preserves the 7-step loop and cuts only non-essential work.

| Day | Date | Focus | Must ship by end of day |
|---|---|---|---|
| D-3 | Dec 1 | M0 dataset + M1 claims + M3 policy | Dataset + claims extract + policy drift detected |
| D-2 | Dec 2 | M2 Stripe + M4 Git + M5 core | Refund + notification + policy failures all detected; classifier + severity |
| D-1 | Dec 3 | M5 UI + evidence + fix + reverify | 5 screens working; before/after delta |
| D-0 | Dec 4 | M6 demo + validation + submission | Demo rehearsed, video/screenshots, Devpost submitted |

**Compression rules:**
- Build the 3 demo failures first; generalize only if time remains.
- UI can be minimal (no animations, no polish) until D-1.
- Video recording is a hard backup: record at D-1 even if polish continues.
- Submit early on D-0; do not wait until the last hour.

---

## 7. Daily Plan (compressed)

**D-3 (Dec 1)**
- Seed demo dataset (traces, Stripe fixtures, policy v3/v4, git fixture).
- Claim schema + extractor + normalizer.
- Policy parser + comparator + version resolver.
- Gate: `claims/extract` returns 3 structured claims; policy drift detected on Failure C.

**D-2 (Dec 2)**
- Stripe connector + refund validator.
- Git connector + diff validator + outbox check.
- Failure classifier + severity + grouping.
- Gate: `verify` returns 3 FAILED/STALE results with correct categories.

**D-1 (Dec 3)**
- 5 UI screens (Upload, Results, Failure, Fix, Before/After).
- Evidence builder + remediation + reverification.
- Record backup demo video.
- Gate: full 7-step loop clickable end to end.

**D-0 (Dec 4)**
- Rehearse 150s script 3×.
- Screenshots, README, architecture blurb.
- Submit Devpost + repo link + video.
- Gate: submission confirmed before deadline.

---

## 8. Scope Lock (frozen)

**In scope (MVP only):**

- Stripe, Git, Policy connectors.
- 6-type failure taxonomy.
- 3 demo failures.
- Fix suggestion (preview only).
- Reverification.
- 5 UI screens.
- One-command demo.

**Out of scope (do not build):**

- Slack, Email providers, Jira, Grafana, Database checks, Webhooks, Auto-fix/PR creation.
- Auth, multi-tenancy, billing, RBAC.
- Analytics dashboards, tracing explorer, eval platform, agent framework, generic proxy.
- Chat-with-traces.

**Scope-creep rule:** any new idea must answer *"does this help compare Claim vs Reality for the 3 demo failures?"* If no → delete it.

---

## 9. Demo Success Criteria (frozen)

The demo is successful when, in **150 seconds**, a judge sees:

1. A support agent claim a refund, a notification, and a policy application.
2. ProofLoop extract all three claims.
3. ProofLoop show reality from Stripe, Git, and Policy.
4. Three mismatches, correctly classified and ranked.
5. Evidence for each (claim vs reality vs gap).
6. A suggested fix (file/prompt/patch).
7. Reverification: 3 failures → 0, 100% improvement.

---

## 10. Definition of Done (per milestone)

A milestone is done only when:

- [ ] Its acceptance criteria pass on the demo dataset.
- [ ] Its output is persisted (SQLite) and retrievable via API.
- [ ] It is covered by at least one automated or scripted check.
- [ ] It does not require internet at demo time.
- [ ] It does not add anything outside the scope lock.

---

## 11. Stage 2 Exit Criteria

- [x] Milestones defined (M0–M6)
- [x] Acceptance criteria defined
- [x] Dependency graph complete (`DEPENDENCY_GRAPH.md`)
- [x] Critical path identified
- [x] Risk register approved (`RISK_REGISTER.md`)
- [x] MVP cut strategy defined
- [x] Build order frozen (`BUILD_ORDER.md`)
- [x] Scope lock frozen
- [x] Demo success criteria frozen
- [x] Acceptance criteria frozen (`ACCEPTANCE_CRITERIA.md`)

Once frozen → **Stage 3 — Core Engine Development**.
