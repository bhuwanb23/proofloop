# ACCEPTANCE_CRITERIA.md — ProofLoop v1

**Stage:** 2.5 — Acceptance Criteria
**Project:** ProofLoop — Reality Verification Layer for AI Systems (codename SilentFail)
**Status:** Defined (frozen). No code yet.
**Depends on:** `stage-2/SPRINT_PLAN.md`, `stage-1/API_SPEC.md`, `stage-1/UX_SPEC.md`

---

## 1. Purpose

Acceptance criteria are the contract for "done". Each criterion is **testable** (given/when/then) and has a **verification method** (automated test, scripted check, or manual rehearsal).

---

## 2. Global MVP Acceptance (the 7-step loop)

The MVP is accepted only when all 7 steps pass on the 3 demo failures:

| # | Step | Test | Pass condition |
|---|---|---|---|
| 1 | Agent makes claim | load demo traces | 3 claims present in traces |
| 2 | ProofLoop extracts claim | `POST /claims/extract` | returns 3 structured claims with `source_span` |
| 3 | ProofLoop fetches artifact | `POST /verify` | Stripe/Git/Policy artifacts fetched (or snapshot used) |
| 4 | ProofLoop detects mismatch | `POST /verify` | 3 non-VERIFIED results (2 FAILED, 1 STALE) |
| 5 | ProofLoop explains mismatch | `GET /failures/{id}` | each failure has claim, reality, gap evidence |
| 6 | ProofLoop suggests fix | `GET /suggestions/{id}` | each failure has explanation + file + prompt |
| 7 | ProofLoop re-verifies | `POST /runs/{id}/reverify?variant=fixed` | before 3 → after 0, improvement 100% |

**Verification method:** one scripted E2E test over the demo dataset.

---

## 3. Per-Milestone Acceptance Criteria

### M0 — Demo Dataset

| ID | Given | When | Then |
|---|---|---|---|
| M0-1 | demo traces | loaded | exactly 3 claims present |
| M0-2 | demo dataset | verified | Failure A = MISSING, Failure B = MISSING, Failure C = STALE |
| M0-3 | fixed variant | verified | 0 failures |

**Method:** fixture assertion script.

---

### M1 — Claim Intelligence

| ID | Given | When | Then |
|---|---|---|---|
| M1-1 | `"Refund of $50 issued."` | extract | `{type:"refund", amount:50}` |
| M1-2 | `"I've emailed the customer the confirmation."` | extract | `{type:"notification"}` |
| M1-3 | `"Applied the 14-day refund policy."` | extract | `{type:"policy_apply", version:"v3"}` |
| M1-4 | any demo trace | extract | every claim has non-empty `source_span` |
| M1-5 | ambiguous text | extract | claim flagged (confidence < 0.7) rather than silently guessed |

**Method:** pytest table-driven cases + fixture check.

---

### M3 — Policy Verification

| ID | Given | When | Then |
|---|---|---|---|
| M3-1 | claim used v3, active v4 | verify | `STALE`, `gap_type=stale` |
| M3-2 | claim used v4, active v4 | verify | `VERIFIED` |
| M3-3 | refund window exceeded | verify | `POLICY_MISMATCH` |
| M3-4 | policy doc malformed | verify | `UNKNOWN` with reason (no crash) |

**Method:** pytest with v3/v4 fixtures.

---

### M2 — Stripe Verification

| ID | Given | When | Then |
|---|---|---|---|
| M2-1 | claim refund $50, no refund | verify | `FAILED`, `MISSING_ARTIFACT` |
| M2-2 | claim refund $50, refund $20 | verify | `FAILED`, `WRONG_ARTIFACT` |
| M2-3 | claim refund $50, refund pending | verify | `PARTIAL`, `PARTIAL_COMPLETION` |
| M2-4 | claim refund $50, refund succeeded $50 | verify | `VERIFIED` |
| M2-5 | Stripe unreachable | verify | `UNKNOWN` with reason (no crash) |

**Method:** pytest with snapshot fixtures (no network).

---

### M4 — Git Verification

| ID | Given | When | Then |
|---|---|---|---|
| M4-1 | claim "fixed auth.py", no diff | verify | `FAILED`, `MISSING_ARTIFACT` |
| M4-2 | claim "fixed auth.py", file changed | verify | `VERIFIED` |
| M4-3 | claim "sent email", no `sent-log.json` entry | verify | `FAILED`, `MISSING_ARTIFACT` |
| M4-4 | claim "sent email", matching entry | verify | `VERIFIED` |

**Method:** pytest against bundled git fixture.

---

### M5 — Failure Intelligence + UI

| ID | Given | When | Then |
|---|---|---|---|
| M5-1 | 3 verdicts | classify | 2 MISSING_ARTIFACT + 1 STALE_ARTIFACT |
| M5-2 | failures | severity | ranked Critical/High/High with correct scores |
| M5-3 | failures | group | grouped by category + root cause (no spam) |
| M5-4 | failure detail | open | claim / reality / gap visible |
| M5-5 | failure detail | fix | explanation + file + prompt + patch preview |
| M5-6 | reverify | compare | 3 → 0, improvement 100% |
| M5-7 | a judge | views Results | understands findings in **< 15 s** |
| M5-8 | all screens | render | no console errors; all states handled |

**Method:** E2E script + manual judge test (ask 3 strangers).

---

### M6 — Demo Package

| ID | Given | When | Then |
|---|---|---|---|
| M6-1 | clean machine | `docker compose up` | app reachable < 5 min |
| M6-2 | no internet | run demo | all 3 failures detected, no crash |
| M6-3 | 150s script | rehearse | completes within 150 ± 10 s |
| M6-4 | demo run | execute | no debugging, no terminal steps |
| M6-5 | backup | recorded | video exists and plays |

**Method:** clean-machine dry run + timed rehearsal.

---

## 4. Demo Acceptance (judge-facing)

The demo passes if, in one continuous run:

1. Upload/demo dataset → results in < 30 s.
2. Results screen shows 3 claims, 3 failures, 0 verified, impact score.
3. Each failure opens with claim vs reality vs gap.
4. Fix suggestion shows file + prompt + patch preview.
5. Reverification shows 3 → 0 with improvement %.
6. No error toasts, no empty states, no network dependency.
7. Runs within 150 s.

**Judge 15-second test:** show only the Results screen; ask a stranger "what's wrong and why does it matter?" Pass if they answer correctly in < 15 s.

---

## 5. Non-Functional Acceptance

| ID | Criterion | Pass condition |
|---|---|---|
| NF-1 | Determinism | same input + artifact → same verdict, 10/10 runs |
| NF-2 | Reproducibility | `docker compose up` yields identical demo |
| NF-3 | Performance | full demo run < 30 s |
| NF-4 | Traceability | every claim → `source_span`; every verdict → evidence |
| NF-5 | Idempotency | re-running verify on unchanged run is safe |
| NF-6 | Offline | demo works with no internet |

---

## 6. Scope Acceptance

| ID | Criterion | Pass condition |
|---|---|---|
| SC-1 | Connectors | exactly Stripe, Git, Policy |
| SC-2 | Taxonomy | 6 types implemented (Policy Drift mapped) |
| SC-3 | No auth/multi-tenancy/billing | absent |
| SC-4 | No analytics/tracing explorer | absent |
| SC-5 | Fix is preview-only | no auto-apply |

---

## 7. Acceptance Checklist (freeze before Stage 3)

- [ ] Global MVP 7-step loop defined and testable
- [ ] Per-milestone criteria defined (M0–M6)
- [ ] Demo acceptance defined
- [ ] Judge 15-second test defined
- [ ] Non-functional criteria defined
- [ ] Scope criteria defined
- [ ] Every criterion has a verification method

---

## 8. Stage 2 Exit Criteria (final)

- [x] Milestones defined
- [x] Acceptance criteria defined
- [x] Dependency graph complete
- [x] Critical path identified
- [x] Risk register approved
- [x] MVP cut strategy defined
- [x] Build order frozen
- [x] Scope lock frozen
- [x] Demo success criteria frozen

**Outcome:** the project is reduced to a single executable roadmap. Uncertainty is near zero. Ready for **Stage 3 — Core Engine Development**.
