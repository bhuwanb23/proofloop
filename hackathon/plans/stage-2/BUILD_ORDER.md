# BUILD_ORDER.md — ProofLoop v1

**Stage:** 2.3 — Build Order
**Project:** ProofLoop — Reality Verification Layer for AI Systems (codename SilentFail)
**Status:** Defined (frozen). No code yet.
**Depends on:** `stage-2/DEPENDENCY_GRAPH.md`, `stage-2/SPRINT_PLAN.md`

---

## 1. Principle

> **Never follow architecture order. Follow dependency order.**

Architecture order builds layers top-down (frontend → auth → dashboard → settings → billing). Dependency order builds the demo bottom-up (dataset → claims → verify → UI → demo).

**Wrong:**
```
Frontend → Authentication → Dashboard → Settings → Billing
```

**Correct:**
```
Dataset → Claims → Policy Verification → Stripe Verification
→ Failure Engine → Fix Engine → UI → Demo
```

---

## 2. Frozen Build Sequence

| # | Step | Input | Output | Done when |
|---|---|---|---|---|
| 1 | **Demo dataset** | demo narrative | traces (before/fixed), Stripe fixtures, policy v3/v4, git + outbox fixture | 3 failures reproduce deterministically |
| 2 | **Claim schema + ingestion** | traces | `Claim` records with `source_span` | 3 claims extracted from 3 traces |
| 3 | **Verification engine (core)** | claim + artifact interface | `VERIFIED/FAILED/PARTIAL/STALE/UNKNOWN` | rules pass table-driven unit tests |
| 4 | **Policy validator** | claim + policy docs | policy drift verdict | Failure C detected as STALE |
| 5 | **Stripe validator** | claim + Stripe fixture | refund verdict | Failure A detected as MISSING |
| 6 | **Git validator** | claim + git/outbox | diff/commit/outbox verdict | Failure B detected as MISSING |
| 7 | **Failure grouping** | verdicts | classified + severity-ranked + grouped failures | 3 failures ranked Critical/High/High |
| 8 | **UI** | APIs | 5 screens | full loop clickable end to end |
| 9 | **Demo script** | working app | 150s rehearsal + backup video | runs to time, no debugging |

**Note:** Step 4 (Policy) precedes step 5 (Stripe) because Policy is the simplest deterministic check and validates the pipeline fastest (critical path A). This is intentional and differs from milestone ID order (M2 Stripe, M3 Policy).

---

## 3. Why This Order

| Step | Why it comes here |
|---|---|
| Dataset first | De-risks the narrative; every later test is concrete. |
| Claims second | Everything downstream consumes claims. |
| Verification core third | The product's moat; must be deterministic before connectors. |
| Policy fourth | Simplest connector; proves the loop end to end. |
| Stripe fifth | Highest-impact failure; needs the loop already working. |
| Git sixth | Adds the third failure; first to cut. |
| Failure grouping seventh | Turns verdicts into judge-readable failures. |
| UI eighth | Renders what already works; never blocks the engine. |
| Demo ninth | Packaging; last but non-negotiable. |

---

## 4. Definition of Shippable Slice (per step)

Each step must leave the system **runnable**, even if incomplete:

- Step 1: a script that loads and prints the demo traces.
- Step 2: `POST /claims/extract` returns 3 claims.
- Step 3: `POST /verify` returns verdicts with a stubbed artifact.
- Step 4: Failure C verdict appears.
- Step 5: Failure A verdict appears.
- Step 6: Failure B verdict appears.
- Step 7: `GET /failures` returns 3 ranked failures.
- Step 8: UI renders all 5 screens against real APIs.
- Step 9: demo runs 150s without touching a terminal.

---

## 5. Timebox (compressed for Dec 4 deadline)

| Step | Timebox | Hard stop |
|---|---|---|
| 1 Dataset | 0.5 day | end D-3 morning |
| 2 Claims | 0.5 day | end D-3 midday |
| 3 Verification core | 0.5 day | end D-3 afternoon |
| 4 Policy | 0.25 day | end D-3 |
| 5 Stripe | 0.5 day | end D-2 morning |
| 6 Git | 0.5 day | end D-2 midday |
| 7 Failure grouping | 0.5 day | end D-2 |
| 8 UI | 1 day | end D-1 |
| 9 Demo | 0.5 day | D-0 morning |

If a step exceeds its hard stop, apply the cut strategy (§6) — do not extend.

---

## 6. Cut Order (if slipping)

1. **Git validator (step 6)** → drop demo Failure B.
2. **Stripe live** → replace with local snapshot fixture.
3. **Git live** → replace with local fixture.

**Never cut:** claims, policy, failure detection, demo.

---

## 7. Build Order Exit Checklist

- [x] Correct vs wrong order stated
- [x] 9-step sequence frozen with inputs/outputs
- [x] Rationale per step
- [x] Shippable slice per step
- [x] Timeboxes set
- [x] Cut order defined
- [x] "Never cut" list defined
