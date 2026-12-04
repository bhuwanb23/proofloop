# ProofLoop — Project Story (Devpost Submission)

> **Project name (≤60 chars):** `ProofLoop: Reality Verification Layer for AI Systems`
> **Elevator pitch (≤200 chars):** `ProofLoop verifies every AI claim against real-world artifacts — Stripe, Git, and policy docs — catches silent failures before customers do, and proves the fix worked.`

---

## Built with

Python · FastAPI · Uvicorn · Pydantic · Next.js · React · TypeScript · Tailwind CSS · SQLite · Docker · Docker Compose · GitHub Actions · Pytest · Ruff · httpx · python-dotenv · OpenAPI · REST API · ESLint · PostCSS · Autoprefixer · Node.js · Git · Stripe API · LLM (optional)

---

## Inspiration

Today's AI systems are trusted with customer support, payments, compliance checks, and operational decisions. Companies invest heavily in monitoring, tracing, and observability platforms — yet one critical gap remains: an AI system can confidently claim it completed an action even when reality says otherwise. Most organizations discover these failures only after a customer complains. By then, trust is already lost.

We were inspired by a single, uncomfortable observation: **observability records what the AI *said*. It does not verify whether it was *true*.** That distinction — between recording a claim and validating reality — is the blind spot behind most silent AI failures. We set out to close it by building a *Reality Verification Layer* that sits between the AI and the customer and asks one question: *did reality agree?*

The flagship moment that crystallized the idea: a support agent reporting `Success Rate = 97%` while still running Policy v3 against an active Policy v4 — affecting 386 customers. Nothing crashed. No alert fired. The customer discovered it first.

## What it does

ProofLoop extracts claims from AI agent traces, fetches the real artifacts (Stripe transactions, Git commits, policy documents), and reports where the agent's claim and reality disagree — with evidence, severity, a suggested fix, and a before/after re-verification.

For every AI action, ProofLoop performs:

```
Claim → Artifact Verification → Failure Detection → Root Cause Analysis → Fix Recommendation → Reverification
```

**Verification paths:**

| AI Claim | Verified Against | Gap Types Surfaced |
|---|---|---|
| Refund completed | Stripe transaction / refund record | `MissingArtifact`, `WrongArtifact`, `PartialCompletion` |
| Policy decision | Active policy document (v3 vs v4) | `PolicyMismatch`, `StateDrift`, `StaleArtifact` |
| Code change applied | Git commit / diff | `StateDrift`, `StaleArtifact` |

ProofLoop does not ask *"What did the AI say?"* — it asks *"Did reality agree?"*

### Locked demo outcomes (three flagship failures)

| Failure | Before | After | Improvement | Prevented |
|---|---:|---:|---:|---:|
| Refund Missing | 87 | 2 | 97.7% | 85 |
| Policy Drift | 386 | 16 | 95.8% | 370 |
| Email Mismatch | 52 | 5 | 90.4% | 47 |
| **Total** | **525** | **23** | **95.6%** | **519** |

### Formulas

**Improvement (reverification):**

```
improvement % = (before − after) / before × 100
prevented     = before − after
```

- Truncated to one decimal (never rounded up) when `before_count ≥ 100`; conventional one-decimal rounding otherwise.
- Bands: `Excellent ≥ 90`, `Strong 70–89`, `Moderate 40–69`, `Weak 10–39`, `None < 10`.

Example (Policy Drift): `(386 − 16) / 386 × 100 = 95.85% → 95.8%`.

**Verification match score:**

```
score ∈ [0.0, 1.0]   PASS=1.0 · PARTIAL=0.5 · STALE=0.25 · FAIL=0.0
```

**Severity score:**

```
Severity Score = Impact × Radius × Frequency        (each 1..10)
```

| Band | Threshold | Priority Label |
|---|---:|---|
| Critical | ≥ 500 | Fix Immediately |
| High | 200–499 | Fix This Sprint |
| Medium | 80–199 | Monitor |
| Low | < 80 | Informational |

- `Impact` — damage caused (customer harm 10, financial loss 9, trust damage 8, compliance 8, engineering 5, cosmetic 2).
- `Radius` — blast radius from affected entity count: `1 / 3 / 5 / 8 / 10`.
- `Frequency` — occurrence count: `1 / 3 / 5 / 8 / 10`.

**Confidence (weakest-evidence-governs):**

```
confidence = min(confidence_i)   across all checks
```

| Evidence tier | Value |
|---|---:|
| Direct | 0.99 |
| Strong | 0.90 |
| Partial | 0.75 |
| Ambiguous | 0.50 |
| Unknown | < 0.50 |

Bands: `Very High 90–100%`, `High 75–89%`, `Medium 60–74%`, `Low < 60%`. Low-confidence causes are labeled *Possible Cause* with `definitive = false`.

**Root-cause confidence (composite):**

```
root_cause_confidence =
    0.40 × evidence_match
  + 0.30 × cluster_consistency
  + 0.20 × historical_pattern_strength
  + 0.10 × rule_certainty
```

**Multi-connector consensus** (e.g. a refund claim carrying policy context):

```
verdict     = worst(verdict_i)            # PASS < PARTIAL < STALE < FAIL
severity    = max(severity_i)
confidence  = min(confidence_i)
```

## How we built it

### Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI (Python) — verification core, connectors, REST API |
| Frontend | Next.js — 5 judge-facing screens (Dashboard, Failure Explorer, Evidence Viewer, Fix Panel, Before/After View) |
| Shared contracts | TypeScript |
| Data | SQLite (offline-first) |
| Infra | Docker Compose, GitHub Actions CI |
| Tests | 343+ unit / integration / scenario tests |

### Verification pipeline

```
AI Trace
  → Claim Extraction
  → Connector Framework (Stripe · Policy · Git)
  → Verification Engine (rule-first, evidence-backed)
  → Failure Intelligence (classifier + grouping)
  → Severity Engine  (Impact × Radius × Frequency)
  → Root Cause Engine
  → Fix Recommendation Engine
  → Reverification Engine
  → Evidence Builder → Executive Report → Dashboard
```

### Verification states (only four exist in MVP)

| State | Meaning |
|---|---|
| `PASS` | reality fully supports the claim |
| `FAIL` | reality contradicts the claim |
| `PARTIAL` | reality partially supports the claim |
| `STALE` | claim built on outdated reality |

Claims that cannot be compared (no connector / no readable artifact) are reported separately as **unverifiable**, never as a verdict.

### Gap categories (only six)

`MissingArtifact` · `WrongArtifact` · `PartialCompletion` · `PolicyMismatch` · `StateDrift` · `StaleArtifact`. Everything classifies into one of them.

### Key design decisions (ADRs)

| ADR | Decision |
|---|---|
| ADR-001 | Monorepo: single repo spanning `backend/`, `frontend/`, `shared/`, `demo/`, `docs/`, `tests/`. |
| ADR-002 | FastAPI for the verification core (async, OpenAPI auto-docs, testable). |
| ADR-003 | Rule-first verification: deterministic, evidence-backed rules *before* any LLM reasoning. LLMs are optional and never the source of truth. |

### Determinism guarantees

- No LLM participates in pass/fail.
- Verification IDs derived from claim IDs (`vrf:{claim_id}`).
- No timestamps emitted in results → byte-stable outputs.
- Verification IDs, rules applied, and rules triggered are all recorded for audit.

### Offline-first

The entire demo runs with no external API dependency — SQLite, fixture artifacts, and a seeded dataset. Randomness is never used in source decisions (rendering uses a fixed seed only). `docker compose up` or `uvicorn` + `npm run dev` is enough.

## Challenges we ran into

- **The "confidently wrong" problem:** AI failures are invisible by design — no crash, no alert, no stack trace. We had to build a taxonomy of *silent* failure modes (policy drift, missing refunds, email mismatches) and a severity model that surfaces them without noise.
- **Evidence fidelity:** verification is only as good as the artifact fetch. Building connectors (Stripe, Git, policy docs) with consistent schemas, retry, and offline fixtures was the largest engineering effort.
- **Rule-first vs. LLM-first:** resisting the temptation to let an LLM "decide" truth. We committed to deterministic, evidence-backed rules (ADR-003), which made results reproducible, auditable, and defensible in front of judges.
- **Before/after proof:** a fix recommendation is worthless unless you can prove it worked. Designing the reverification engine and the `386 → 16` before/after view required re-running the full pipeline on the patched state and diffing.
- **Demo determinism:** every number, screenshot, and video frame had to be reproducible. We locked the dataset, the scenarios, and the expected outputs, then wrote 343+ tests against them.
- **Consensus under disagreement:** when multiple connectors support one claim, the worst verdict governs — a subtle but critical choice that prevents a strong Stripe result from masking a stale policy.

## Accomplishments that we're proud of

- **A new category:** Reality Verification — not observability, not monitoring, but *verification* of AI claims against reality.
- **End-to-end pipeline in one repo:** claim extraction → connectors → verification → failure intelligence → root cause → fix → reverification → evidence report → 5-screen UI.
- **Locked, reproducible impact:** `386 → 16` (95.8%), `519` customer-facing failures prevented across three scenarios.
- **Offline, deterministic demo:** runs with `docker compose up` or `uvicorn` + `npm run dev`, no API keys required for the core flow.
- **343+ passing tests** covering unit, integration, verification, and scenario validation.
- **A 60-second story-driven launch video** (motion engine, synthesized soundtrack, storyboard) plus a 150-second judge demo video and a 20-second brag cut.
- **Byte-stable, auditable outputs:** no timestamps, deterministic IDs, full `rules_applied` / `rules_triggered` trace.

## What we learned

- The most dangerous AI failures are the quiet ones — the system reports success while reality disagrees.
- Observability tells you *what happened in the AI*. Verification tells you *whether it was true*. These are different layers.
- Determinism beats cleverness: rule-first verification made the product testable, auditable, and trustworthy.
- Judges and customers don't want features — they want a before/after. `386 → 16` communicates more than any architecture diagram.
- Shipping a complete, offline, reproducible demo beats a half-finished live integration.
- The weakest evidence governs: aggregation must be `min()`, not `mean()`, or you manufacture false confidence.

## What's next for ProofLoop

- **Connectors at scale:** GitHub, Jira, Zendesk, Salesforce, and custom webhook connectors beyond Stripe / policy / Git.
- **Continuous verification:** move from on-demand runs to always-on reality checks with alerting and SLAs.
- **Confidence calibration:** per-claim confidence intervals and drift dashboards over time.
- **Multi-agent support:** verify claims across chains of agents, not single-agent traces.
- **Enterprise:** SSO, audit logs, role-based evidence access, and compliance exports.
- **Open-source the verification core** so any AI system can adopt reality verification as a standard layer.

> *"AI systems don't fail when they crash. They fail when they confidently tell you something happened that never did. ProofLoop ensures reality gets the final vote."*