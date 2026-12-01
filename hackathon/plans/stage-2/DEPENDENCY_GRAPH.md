# DEPENDENCY_GRAPH.md — ProofLoop v1

**Stage:** 2.2 — Dependency Graph
**Project:** ProofLoop — Reality Verification Layer for AI Systems (codename SilentFail)
**Status:** Defined (frozen). No code yet.
**Depends on:** `stage-1/SYSTEM_ARCHITECTURE.md`, `stage-2/SPRINT_PLAN.md`

---

## 1. Purpose

This document answers: **what blocks what?** It defines the dependency DAG, the critical paths, what can run in parallel, and what to cut first if the schedule slips.

---

## 2. Core Dependency Tree

```
Demo Dataset (M0)
       │
       ▼
Claim Extraction (M1)
       │
       ▼
Verification Engine (M5 core)
       │
 ┌─────┼──────┐
 ▼     ▼      ▼
Policy Stripe  Git
 (M3)   (M2)   (M4)
       │
       ▼
Failure Classifier (M5)
       │
       ▼
Severity Engine (M5)
       │
       ▼
Fix Generator (M5)
       │
       ▼
Frontend (M5)
       │
       ▼
Demo Package (M6)
```

**Hard rule:** the demo dataset is the root. Nothing is built that cannot be tested against it.

---

## 3. Node Definitions

| Node | Depends on | Produces | Blocks |
|---|---|---|---|
| **M0 Demo Dataset** | — | traces, fixtures, policy docs, git fixture | M1, all connectors, M6 |
| **M1 Claim Extraction** | M0 | structured claims | verification engine, connectors, M5 |
| **Verification Engine** | M1 | verdicts (deterministic) | connectors integration, M5 |
| **M3 Policy Verification** | M1, M0 | policy drift verdicts | M5 classifier, demo Failure C |
| **M2 Stripe Verification** | M1, M0 | refund/payment verdicts | M5 classifier, demo Failure A |
| **M4 Git Verification** | M1, M0 | diff/commit/outbox verdicts | M5 classifier, demo Failure B |
| **Failure Classifier** | verdicts from M2/M3/M4 | failure categories | severity, evidence, fix |
| **Severity Engine** | classifier | ranked failures | UI results screen |
| **Evidence Builder** | verdicts + artifacts | claim/artifact/gap | failure detail screen |
| **Fix Generator** | classifier + evidence | file/prompt/patch | fix screen |
| **Reverification** | verification engine + fixed dataset | before/after delta | before/after screen, demo |
| **Frontend** | all APIs | 5 screens | M6 |
| **M6 Demo Package** | all of the above | runnable demo + video | submission |

---

## 4. Critical Paths

### Critical Path A — Policy demo (fastest usable demo)
```
Dataset → Claims → Policy Verification → UI
```
This alone produces a usable demo (one failure, end to end). **Build this first.**

### Critical Path B — Money demo
```
Dataset → Claims → Stripe → UI
```
Adds the highest-impact failure (refund missing).

### Critical Path C — Code/notification demo
```
Dataset → Claims → Git → UI
```
Adds the third failure (notification mismatch) and code-change claims.

**Full demo = A + B + C + Failure Intelligence + Fix + Reverification.**

---

## 5. Execution Order vs Milestone IDs

Milestone **IDs** (M1–M6) are labels. **Execution order** follows demo value:

```
M0 Dataset
  → M1 Claims
  → M3 Policy        (critical path A, powers demo)
  → M2 Stripe        (critical path B)
  → M4 Git           (critical path C)
  → M5 Failure+UI
  → M6 Demo
```

Rationale: Policy is the simplest deterministic check and produces a complete loop fastest; it validates the whole pipeline before Stripe/Git complexity is added.

---

## 6. Parallelization Opportunities

| Track | Can run in parallel with | Notes |
|---|---|---|
| Policy connector | Stripe connector | independent adapters over the same interface |
| Git connector | UI shell | UI can mock API responses until backend is ready |
| Severity engine | Evidence builder | both consume classifier output |
| Fix generator | Frontend polish | fix text can be stubbed then filled |
| Demo script writing | M5 build | script is content, not code |

**Do not parallelize** claim extraction with connectors — connectors need the claim schema.

---

## 7. Blocking Matrix

| If this is blocked… | …then these are blocked |
|---|---|
| M0 dataset | everything |
| M1 claims | all connectors, verification, UI results |
| Claim schema | claim extractor, connectors, fix generator |
| Verification engine | classifier, severity, evidence, reverify |
| Classifier | severity, grouping, fix, failure screen |
| Any connector | that failure's verdict, its demo failure |
| Reverification | before/after screen, demo finale |

---

## 8. Fallback / Cut Strategy

If the schedule slips, cut in this order (first cut first):

1. **Cut Git Verification (M4).**
   - Demo drops Failure B (notification).
   - Keep A + C (refund + policy). Demo still tells a coherent story.
2. **Cut Stripe live integration.**
   - Replace with a **mocked artifact snapshot** (local JSON shaped like a Stripe response).
   - Demo still shows refund mismatch deterministically, no network.
3. **Cut Git live integration** (if not already).
   - Replace with a local fixture read.

**Never cut:**
- Claim Extraction
- Policy Verification
- Failure Detection
- Demo

> These ARE the product. Cutting them leaves nothing to judge.

---

## 9. External Dependencies & Assumptions

| Dependency | Assumption | Fallback |
|---|---|---|
| Stripe API | test mode key available; read-only | local snapshot fixture |
| Git | local repo fixture committed | bundled fixture repo |
| Policy docs | v3 + v4 markdown in repo | bundled |
| LLM provider | API key available; low latency | rules-only mode |
| Docker | installed on demo machine | `run_demo.sh` (no Docker) |

**No internet at demo time.** All external calls have a local fallback.

---

## 10. Dependency Exit Checklist

- [x] Core tree defined
- [x] Node dependencies + blocks defined
- [x] Critical paths A/B/C identified
- [x] Execution order vs IDs resolved
- [x] Parallelization opportunities identified
- [x] Blocking matrix defined
- [x] Cut strategy defined (and "never cut" list)
- [x] External dependencies + fallbacks defined
