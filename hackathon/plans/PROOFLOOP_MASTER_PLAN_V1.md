# ProofLoop Master Plan v1.0

**Project:** ProofLoop — Reality Verification Layer for AI Systems (codename SilentFail)
**Hackathon:** Hack4TodayOrg LaunchPad Hacks, deadline Dec 4, 2026.
**Status:** Plan written. Not yet executed (stages 1–10 pending).
**Tagline:** "Observability records what the AI said. Reality Verification checks whether reality agrees."

---

## Current Status

- Stage 0 — Discovery & Definition: ✅ COMPLETE (Empathize, Define, Ideate).
- Stages 1–10: ⏳ Pending (not started).
- No code written yet. Do not start coding until Stage 1.1 (System Architecture) is locked.

---

## Stage 0 — Discovery & Definition ✅ COMPLETE

### 0.1 Empathize ✅
Understand trends, pains, users, market.

Deliverables:
- 78 pain points (5 waves + cross-cutting)
- Competitor map (4 categories)
- User segments (sweet spot: Developers, Founders, AI Builders)
- Opportunity map (22 opportunities, 10 clusters, 3 super-clusters)

Status: ✅ Complete

### 0.2 Define ✅
Lock: target user, JTBD, category, wedge, north star.

Deliverables:
- Product thesis (Reality Verification Layer)
- Category definition (vs. observability/tracing/evals)
- 10-second differentiation (LangSmith/Langfuse/Braintrust/Arize)
- Reality Verification Model (Claim → Evidence → Reality → Gap → Impact → Fix)
- Magical demo script (150s)
- MVP kill list
- Friction narrative sheets (3 finalists)
- Define Sprint 0/1/Final (JTBD, economics, alternatives, wedge, journey, metric)
- PRD v1

Status: ✅ Complete

### 0.3 Ideate ✅
Explore: SilentFail, LaunchGuard, CostLens. Select: ProofLoop.

Deliverables:
- 8 HMW questions
- 10 core ideas (8 selected for MVP)
- 12 v2 expansion ideas
- 6 alternative approaches
- 6 moonshots
- 5 idea clusters
- Prioritization (Impact vs Effort)

Status: ✅ Complete

---

## Stage 1 — Product Design

**Detailed specs (split by deliverable):** `hackathon/plans/stage-1/SYSTEM_ARCHITECTURE.md`, `hackathon/plans/stage-1/DOMAIN_MODEL.md`, `hackathon/plans/stage-1/API_SPEC.md`, `hackathon/plans/stage-1/UX_SPEC.md`. Index/overview: `hackathon/plans/STAGE_1_PRODUCT_DESIGN.md`.

**Goal:** Turn idea into an implementable system.

### 1.1 System Architecture
Define: Frontend, Backend, Verification Engine, Artifact Connectors, Storage, LLM Layer.

Outputs: architecture diagrams, service map, data flow.

Deliverables: `SYSTEM_ARCHITECTURE.md`

### 1.2 Domain Model
Define entities: Claim, Artifact, VerificationResult, FailureMode, FixSuggestion, VerificationRun.

Outputs: ERD and schemas.

Deliverables: `DOMAIN_MODEL.md`

### 1.3 API Design
Define: `POST /claims/extract`, `POST /verify`, `GET /runs`, `GET /failures`.

Deliverables: `API_SPEC.md`

### 1.4 UX Design
Define all screens:
- Screen 1: Upload Run
- Screen 2: Verification Results
- Screen 3: Failure Mode View
- Screen 4: Fix Suggestion View
- Screen 5: Before/After Comparison

Deliverables: `UX_SPEC.md`

---

## Stage 2 — Sprint Planning

**Detailed specs (split by deliverable):** `hackathon/plans/stage-2/SPRINT_PLAN.md`, `hackathon/plans/stage-2/DEPENDENCY_GRAPH.md`, `hackathon/plans/stage-2/BUILD_ORDER.md`, `hackathon/plans/stage-2/RISK_REGISTER.md`, `hackathon/plans/stage-2/ACCEPTANCE_CRITERIA.md`. Index: `hackathon/plans/stage-2/README.md`.

**Goal:** Convert design into build tasks.

### 2.1 MVP Breakdown
Split into milestones:
- M1 Claims
- M2 Stripe
- M3 Policy
- M4 Git
- M5 UI
- M6 Demo

### 2.2 Dependency Graph
Determine: what blocks what?

### 2.3 Risk Register
Top risks:
- R1: Claim extraction accuracy
- R2: Artifact verification
- R3: Demo reliability
- R4: LLM costs

---

## Stage 3 — Core Engine Development

**This is where coding starts.**

### 3.1 Project Setup
Create: `frontend/`, `backend/`, `shared/`, `demo/`, `docs/`.

### 3.2 Claim Extraction Engine
Build: Raw Trace → Structured Claims.

Output example:
```json
{ "type": "refund", "amount": 50 }
```

### 3.3 Artifact Connector Framework
Common interface: `verify()`, `fetch()`, `normalize()`.

### 3.4 Stripe Connector
Verify: refund, payment, charge.

### 3.5 Policy Connector
Verify: policy versions.

### 3.6 Git Connector
Verify: code changes, commits, files.

### 3.7 Verification Engine
Core logic: Claim vs Artifact.

Produces: PASS, FAIL, PARTIAL, STALE.

---

## Stage 4 — Failure Intelligence

**This is where the project becomes interesting.**

### 4.1 Failure Classifier
Types: Missing Artifact, Wrong Artifact, Policy Drift, Partial Completion.

### 4.2 Severity Engine
Formula: Impact × Radius × Frequency.

### 4.3 Failure Clustering
Example: 386 failures → Policy Drift.

### 4.4 Evidence Builder
Generate: Claim, Artifact, Diff.

---

## Stage 5 — Fix Intelligence

### 5.1 Root Cause Generator
Identify likely cause.

### 5.2 Fix Recommendation Engine
Produce: suggested file, suggested prompt, suggested patch.

### 5.3 Reverification Engine
Run after fix. Measure improvement.

---

## Stage 6 — Frontend

**Goal:** Create demo-friendly UX.

### 6.1 Dashboard
Summary.

### 6.2 Failure Explorer
Deep dive.

### 6.3 Evidence Viewer
Proof panel.

### 6.4 Fix Panel
Recommended fix.

### 6.5 Before/After View
Magic moment.

---

## Stage 7 — Demo System

**Most important stage.**

### 7.1 Demo Dataset
Create:
- Failure A: Refund missing
- Failure B: Policy drift
- Failure C: Email mismatch

### 7.2 Demo Script
150 seconds. Lock timing.

### 7.3 Demo Environment
One-command launch: `docker compose up`.

### 7.4 Judge Scenario
Rehearse repeatedly.

---

## Stage 8 — Validation

### 8.1 Internal Testing
Expected outputs.

### 8.2 End-to-End Testing
Full workflow.

### 8.3 Judge Test
Ask strangers: "Do you understand this in 30 seconds?"

### 8.4 Scope Cleanup
Remove anything unnecessary.

---

## Stage 9 — Devpost Submission

### 9.1 Hackathon Narrative
Problem → Failure → ProofLoop → Result.

### 9.2 Screenshots
Curated.

### 9.3 Demo Video
2–3 minutes.

### 9.4 Repository Cleanup
README, Architecture, Setup.

### 9.5 Final Submission
Package everything.

---

## Stage 10 — Stretch Goals (Only If Early)

**Not before.** Only if time permits.

### 10.1 DB Verification
Postgres, SQLite.

### 10.2 Email Verification
Mailgun, Resend, SendGrid.

### 10.3 Webhook Verification
Stripe webhook validation.

### 10.4 Auto-Fix Mode
Generate PRs.

---

## Immediate Next Step

Do not start coding yet.

Start: **Stage 1.1 — System Architecture**.

Deliverables for the next phase (Stage 1) should include:
- Component architecture
- Data flow diagram
- Service boundaries
- Technology stack selection
- Repository structure
- Deployment architecture
- Domain entities
- Build order

Once Stage 1.1 is locked, the build becomes straightforward and much lower risk.

---

## Reference: Existing Artifacts (already complete)

- `hackathon/SUMMARY.md` — consolidated single file (Parts 1–6).
- `hackathon/empathize/*` — Empathize deliverables (pain points, trend, segments, competitors, opportunities, clusters).
- `hackathon/DEFINE_SPRINT_1.md` — Define Sprint 1.
- `hackathon/DEFINE_FINAL.md` — Define Final (PRD v1, MVP scope, naming, etc.).
- `hackathon/SYSTEM_DESIGN_V1.md` — System Design v1 (architecture, schemas, adapters, API, build order, risks).
- `hackathon/IDEATE_PHASE.md` — Ideate phase (features, expansions, alternatives, moonshots, clusters).

**Note:** `SYSTEM_DESIGN_V1.md` already covers much of Stage 1 (architecture, domain model, API, build order, tech stack, risks). Stage 1 deliverables (SYSTEM_ARCHITECTURE.md, DOMAIN_MODEL.md, API_SPEC.md, UX_SPEC.md) can be derived/refined from it during Stage 1.

---

## Status Tracker

| Stage | Name | Status |
|---|---|---|
| 0 | Discovery & Definition | ✅ Complete |
| 1 | Product Design | 📝 Defined (spec written; not built) |
| 2 | Sprint Planning | 📝 Defined (spec written; not built) |
| 3 | Core Engine Development | ⏳ Pending |
| 4 | Failure Intelligence | ⏳ Pending |
| 5 | Fix Intelligence | ⏳ Pending |
| 6 | Frontend | ⏳ Pending |
| 7 | Demo System | ⏳ Pending |
| 8 | Validation | ⏳ Pending |
| 9 | Devpost Submission | ⏳ Pending |
| 10 | Stretch Goals | ⏳ Pending (only if early) |

**Next action:** Stage 1.1 — System Architecture. Do not start coding yet.
