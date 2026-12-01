# SYSTEM_ARCHITECTURE.md — ProofLoop v1

**Stage:** 1.1 — System Architecture
**Project:** ProofLoop — Reality Verification Layer for AI Systems (codename SilentFail)
**Status:** Defined (frozen for build). No code yet.

---

## 1. Purpose of This Document

This document is the single source of truth for **what ProofLoop is made of**, **why each component exists**, **how components communicate**, and **what data flows through the system**. A new engineer should be able to read only this file and know what to build, in what order, and what is explicitly out of scope.

---

## 2. Architectural Goal

Convert an **AI Claim** into **Verified Reality** with **Evidence**, **Severity**, and a **Fix Suggestion** — then **re-verify** after the fix.

```
Claim → Artifact → Verification → Failure → Fix → Reverification
```

## 3. Architectural Philosophy

ProofLoop is **NOT**:

- an Observability Platform
- a Tracing Platform
- an Agent Runtime
- an LLM Gateway
- a Monitoring Dashboard

ProofLoop **IS**:

- a **Reality Verification Engine**

**Rule:** if a component does not help the Claim → Artifact → Verification → Failure → Fix → Reverification loop, it must not exist.

---

## 4. High-Level System

```
┌──────────────────────────────────────────────────────────────┐
│                        FRONTEND (Next.js)                    │
│  Upload Run · Verification Results · Failure Mode · Fix ·     │
│  Before/After                                                 │
└───────────────────────────┬──────────────────────────────────┘
                            │ HTTPS / JSON (REST)
┌───────────────────────────▼──────────────────────────────────┐
│                        API LAYER (FastAPI)                    │
│  Validation · Routing · Job coordination · Response shaping   │
└───────────────────────────┬──────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────┐
│                     VERIFICATION CORE                         │
│  Claim Intelligence · Artifact Connectors · Verification      │
│  Failure Classification · Severity · Grouping · Evidence      │
│  Remediation · Reverification                                 │
└───────┬───────────────┬───────────────┬───────────────┬──────┘
        │               │               │               │
        ▼               ▼               ▼               ▼
   ┌─────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
   │ Stripe  │    │   Git    │    │  Policy  │    │   LLM    │
   │Connector│    │Connector │    │Connector │    │ Provider │
   └─────────┘    └──────────┘    └──────────┘    └──────────┘
                            │
                    ┌───────▼────────┐
                    │ SQLite Storage │
                    └────────────────┘
```

---

## 5. Service Boundaries

ProofLoop is a **modular monolith** for the MVP: one backend process, clean internal module boundaries. No microservices, no message queue, no distributed tracing.

| Boundary | Owns | Must not do |
|---|---|---|
| **Frontend** | Rendering, user input, display | Call Stripe/Git directly; run verification |
| **API Layer** | HTTP contract, validation, orchestration | Contain verification logic |
| **Claim Intelligence** | Trace → structured claims | Fetch artifacts |
| **Artifact Connectors** | Fetch + normalize reality | Decide pass/fail |
| **Verification Engine** | Claim vs Artifact decision | Fetch artifacts; call LLM for decisions |
| **Failure Engines** | Classify, score, group | Modify claims/artifacts |
| **Evidence Engine** | Assemble proof | Invent evidence |
| **Remediation Engine** | Suggest fix (preview only) | Apply fix |
| **Reverification Engine** | Re-run verification, compare | Change scoring rules |
| **Storage** | Persist runs/claims/artifacts/results | Business logic |

**Hard invariant:** the pass/fail decision is made **only** by the Verification Engine using deterministic rules. The LLM may summarize and suggest; it may never override a verification result.

---

## 6. Component Catalog

### Component 1 — Frontend Layer

**Purpose:** Visualize verification results.
**Not:** analytics, observability, monitoring. Only verification.

Responsibilities:

- **Upload Run** — accept a JSON trace or pick the demo dataset.
- **Verification Results** — Verified / Failed / Unknown claims.
- **Failure Group View** — Policy Drift, Missing Artifact, Wrong Artifact, etc.
- **Fix View** — root cause, suggested fix, patch preview.
- **Comparison View** — before vs after.

Technology: **Next.js + React + Tailwind + shadcn/ui**.
Reason: fast hackathon delivery, good default components.

Talks to: API Layer only.

---

### Component 2 — API Layer

**Purpose:** boundary between UI and engine.

Responsibilities: request validation, response formatting, job coordination, future auth.
**Not responsible for:** verification logic.

Technology: **FastAPI** (Python 3.11+).
Reason: fast development, strong typing (Pydantic), easy AI integration.

Talks to: Verification Core (in-process), Storage.

---

### Component 3 — Claim Intelligence Layer

**Purpose:** extract claims from agent outputs.

Input: `{ "trace": "..." }`
Output:
```json
{ "claim_type": "refund", "amount": 50, "customer": "123" }
```

Responsibilities:

- **Claim Detection** — refund issued, email sent, file updated, policy applied.
- **Claim Classification** — natural language → structured action.
- **Claim Normalization** — "Refunded customer" and "I issued a refund" → `refund.execute`.

Method: **rules-first (80%)** — span/JSON-path/regex extraction; **LLM fallback (20%)** only for ambiguous or free-text claims. Every claim keeps `source_span` for traceability.

Talks to: LLM Provider (fallback only), Storage.

---

### Component 4 — Artifact Connector Layer

**Purpose:** fetch reality. This is the core verification source.

Common interface (all connectors implement):

```python
class ArtifactConnector(Protocol):
    def supports(self, claim: Claim) -> bool: ...
    def fetch(self, claim: Claim) -> Artifact | None: ...
    def normalize(self, artifact: Artifact) -> dict: ...
    def verify(self, claim: Claim, artifact: Artifact | None) -> VerificationResult: ...
```

#### Connector A — Stripe Connector
Verifies: refund, charge, payment.
Returns:
```json
{ "status": "succeeded", "amount": 50, "currency": "usd" }
```
Uses Stripe **test mode**. Read-only calls (`GET /v1/refunds`, `GET /v1/charges`, `GET /v1/payment_intents`).

#### Connector B — Git Connector
Verifies: commit, change, modification.
Returns: file list, diff, commit hash.
Uses a **local git repository** (read-only `git diff`, `git show`, `git log`).

#### Connector C — Policy Connector
Verifies: policy version, rules.
Returns: version + rule set (parsed from versioned markdown).
Uses a **versioned policy markdown file** in the repo.

**Future (not MVP):** Database, Webhooks, Email, Slack, CRM.

**Design decision — demo Failure C (notification):** MVP keeps exactly **3 connectors** (Stripe, Git, Policy). The "customer notification never sent" demo failure is modeled as a **Git-verifiable artifact**: the agent claims it wrote a sent-record, and we verify the committed `outbox/sent-log.json` via the Git Connector. Email-provider verification is a Stage 10 stretch goal, not MVP.

---

### Component 5 — Verification Engine

This is the product. The moat. The heart.

Input: Claim, Artifact.
Output: `VERIFIED | FAILED | PARTIAL | STALE | UNKNOWN`.

Logic (deterministic, rule-based):

- Claim: "Refund completed" → expected `{status: succeeded, amount: 50}`.
- Artifact: no refund found → **FAILED** (Missing Artifact).
- Artifact: refund found but amount 20 → **FAILED** (Wrong Artifact).
- Artifact: refund found, amount 50, status pending → **PARTIAL**.
- Artifact: policy v3 while latest v4 → **STALE**.

Talks to: connectors (via interface), Storage. Never calls LLM.

---

### Component 6 — Failure Classification Engine

**Purpose:** convert mismatches into understandable failures.

Canonical taxonomy (6 types, locked):

| Type | Meaning |
|---|---|
| **Missing Artifact** | No evidence exists. |
| **Wrong Artifact** | Evidence disagrees. |
| **Partial Completion** | Only partly completed. |
| **Policy Mismatch** | Policy violated. |
| **State Drift** | Reality changed after the fact. |
| **Stale Artifact** | Outdated information (e.g., old policy version). |

---

### Component 7 — Severity Engine

**Purpose:** prioritize. Without prioritization, 1000 failures = useless.

```
Severity Score = Impact × Frequency × Blast Radius
```

Each factor 1–10. Example: Policy drift = 9 × 8 × 7 = **504**.

Bands: **Critical** (≥ 400), **High** (200–399), **Medium** (80–199), **Low** (< 80).

---

### Component 8 — Failure Grouping Engine

**Purpose:** prevent dashboard spam.

Without grouping: 386 independent failures. With grouping: **Policy Drift — 386 affected**.

Group key: `(category, normalized_root_cause)`.

---

### Component 9 — Evidence Engine

**Purpose:** prove findings.

Shows: **Claim** (what AI said), **Artifact** (what reality says), **Gap** (difference), **Supporting Evidence** (proof).

No proof = no trust. Every failure must carry at least one evidence pointer (trace span, provider object id, file/commit, policy version).

---

### Component 10 — Remediation Engine

**Purpose:** suggest a fix. **Not apply a fix.** Important distinction.

Outputs:

- **Root Cause** — e.g., "Policy v3 cached."
- **Suggested File** — e.g., `policy_loader.py`.
- **Suggested Prompt** — copy-paste for a coding agent.
- **Suggested Patch** — unified diff, **preview only**.

Uses LLM for prose/prompt/patch suggestion; deterministic rules for file/line hints.

---

### Component 11 — Reverification Engine

**Purpose:** unique differentiator.

Most systems stop at Detect. ProofLoop continues: **Detect → Fix → Verify Fix**.

Output: Before 386 → After 16 → **Improvement 95.8%**.

Implementation: re-run the Verification Engine over the same run after the demo dataset is switched to the "fixed" variant; compute delta.

---

## 7. Data Flow

```
Trace Upload
   │  (POST /runs, POST /claims/extract)
   ▼
Claim Extraction            [Claim Intelligence]
   │
   ▼
Artifact Retrieval          [Connectors: Stripe/Git/Policy]
   │
   ▼
Verification                [Verification Engine]
   │
   ▼
Failure Classification      [Failure Classifier]
   │
   ▼
Severity Ranking            [Severity Engine]
   │
   ▼
Evidence Generation         [Evidence Engine]
   │
   ▼
Fix Suggestions             [Remediation Engine]
   │
   ▼
Reverification              [Reverification Engine]
   │
   ▼
UI                          [Frontend]
```

Every stage persists its output to SQLite so any screen can be reloaded without recomputation.

---

## 8. Technology Stack Selection

| Layer | Choice | Rationale |
|---|---|---|
| Frontend | Next.js (App Router) + React + Tailwind + shadcn/ui | Fast UI, good defaults, demo-friendly |
| Backend | Python 3.11 + FastAPI + Pydantic v2 | Fast, typed, easy AI integration |
| Storage | SQLite (file `proofloop.db`) | Zero-ops, reproducible local demo |
| LLM | Provider API (OpenAI/Anthropic), rules-first | Minimize cost/latency; never decides pass/fail |
| Stripe | Test mode, read-only REST | Safe, no real money |
| Git | Local repo, read-only shell calls | No remote dependency |
| Policy | Versioned markdown in repo | Auditable, simple |
| Packaging | Docker + docker compose | One-command demo launch |
| Testing | pytest (backend), Playwright (E2E, optional) | Fast, standard |

---

## 9. Repository Structure

```
proofloop/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app + routers
│   │   ├── api/                    # route handlers
│   │   ├── core/                   # config, db, logging
│   │   ├── models/                 # Pydantic + SQLAlchemy models
│   │   ├── claim_intelligence/     # extractor, normalizer, rules
│   │   ├── connectors/             # base.py, stripe.py, git.py, policy.py
│   │   ├── verification/           # engine, rules, taxonomy
│   │   ├── failure/                # classifier, severity, grouping
│   │   ├── evidence/               # builder
│   │   ├── remediation/            # root cause, fix generator
│   │   ├── reverification/         # rerun + diff
│   │   └── storage/                # repositories
│   ├── tests/
│   └── pyproject.toml
├── frontend/
│   ├── app/                        # Next.js routes/screens
│   ├── components/                 # UI components
│   ├── lib/                        # api client, types
│   └── package.json
├── shared/
│   └── schemas/                    # JSON schemas shared FE/BE
├── demo/
│   ├── dataset/                    # traces + artifacts (A/B/C, before/after)
│   ├── policy/                     # policy v3, v4 markdown
│   ├── repo-fixture/               # git fixture for Git connector
│   └── run_demo.sh
├── docs/                           # this + domain/api/ux specs
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 10. Deployment Architecture

MVP is **local-first**:

- `docker compose up` starts `backend` (port 8000) and `frontend` (port 3000).
- SQLite file mounted as a volume; demo dataset seeded on first run.
- `.env` supplies `STRIPE_SECRET_KEY` (test), `LLM_API_KEY`, `GIT_REPO_PATH`, `POLICY_PATH`.
- No cloud deployment required for judging; a public URL is optional (Stage 9).

```
docker compose
 ├── backend  :8000  → /api/*, /health
 └── frontend :3000  → Next.js UI (calls backend)
```

---

## 11. Build Order (frozen)

1. Demo dataset (3 failures + before/after)
2. Claim schema + ingestion
3. Verification engine (deterministic core)
4. Stripe validator
5. Policy validator
6. Git validator
7. Failure grouping (classifier + severity + grouping)
8. UI (5 screens)
9. Demo script (150s)

Rationale: each step produces a runnable, testable slice; the demo dataset first de-risks the narrative.

---

## 12. Non-Functional Requirements

- **Determinism:** same input + same artifact state → same verdict. LLM output is never part of the verdict.
- **Reproducibility:** `docker compose up` + seeded demo → identical demo in < 5 minutes.
- **Performance:** full demo run < 30 s (3 failures, small dataset).
- **Traceability:** every claim links to `source_span`; every verdict links to an artifact id + evidence pointer.
- **Idempotency:** re-running verification on an unchanged run is safe.
- **Cost:** LLM calls only for claim fallback + fix prose; capped per run.

---

## 13. Security & Privacy (MVP)

- No auth, no multi-tenancy, no PII storage beyond demo data.
- Secrets only via env; never committed.
- Stripe **test mode only**; read-only.
- Git connector read-only; no writes.
- LLM prompts contain only demo trace/artifact data.

---

## 14. Error Handling

| Failure | Behavior |
|---|---|
| Artifact source unreachable | Verdict `UNKNOWN`, reason `artifact_unavailable`, surfaced in UI |
| Claim cannot be parsed | Claim kept with `confidence=0`, marked `unclassified` |
| LLM timeout | Fall back to rules-only; log; never block verdict |
| Invalid trace JSON | `400` with field-level error |

---

## 15. Observability (MVP)

- Structured JSON logs per request (run_id, stage, latency).
- Stage timing recorded per run (extraction, fetch, verify, classify, fix).
- No external APM; logs are enough for a hackathon.

---

## 16. Testing Strategy

- **Unit:** verification rules per failure type (table-driven).
- **Contract:** connector interface conformance (fake artifacts).
- **E2E:** demo dataset → expected 3 failures + expected fixes.
- **Golden:** before/after counts (e.g., 3 → 0 on the fixed dataset).

---

## 17. In Scope vs Out of Scope

**In (MVP):** trace ingest, 3 connectors (Stripe/Git/Policy), claim extraction, deterministic verification, 6-type taxonomy, severity + grouping, evidence panel, fix suggestion (preview), before/after, 5-screen UI, demo dataset, one-command launch.

**Out (kill list):** observability dashboard, tracing explorer, analytics suite, eval platform, agent framework, generic proxy, multi-tenant billing, auto-fix/PR creation, chat-with-traces, extra connectors (Slack/Jira/Salesforce/email), auth/RBAC.

---

## 18. Architecture Exit Checklist

- [x] Component architecture defined (11 components)
- [x] Service boundaries defined
- [x] Data flow defined
- [x] Technology stack selected
- [x] Repository structure defined
- [x] Deployment architecture defined
- [x] Build order frozen
- [x] Non-functional requirements defined
- [x] In/out scope frozen
