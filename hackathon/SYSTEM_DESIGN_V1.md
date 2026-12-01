# System Design v1 — ProofLoop (codename SilentFail)

**Hackathon:** Hack4TodayOrg LaunchPad Hacks, deadline Dec 4, 2026.
**Phase:** System Design (pre-Build). No code written yet.

**Product:** ProofLoop — Reality Verification Layer for AI Systems.
**Tagline:** "Observability records what the AI said. Reality Verification checks whether reality agrees."
**Core job:** "When my AI agent completes a task, I want proof it succeeded, so I can trust automations without manually checking every outcome."

---

## 0. Strategic Narrowing (External Narrative)

For the hackathon, narrow externally to **AI Customer Support Agents only**. All three demo failures are framed as one customer-support workflow, one persona, one narrative:

- **Failure A (money):** Refund claim wrong — agent says refund issued; Stripe shows no refund object.
- **Failure B (communication):** Customer notification never sent — agent says email sent; delivery log shows bounce/failure.
- **Failure C (policy):** Policy version mismatch — agent used policy v3 refund window (14 days) while v4 says 30 days.

Judges follow stories, not architectures. One persona (support agent developer), one workflow (refund handling), one narrative (trust the automation).

---

## 1. Architecture (text diagram)

```
┌─────────────────────────────────────────────────────────────┐
│                        FRONTEND (UI)                        │
│  Single-page dashboard: failure modes, evidence, fixes,      │
│  before/after comparison                                    │
└──────────────────────────┬──────────────────────────────────┘
                           │ REST (JSON)
┌──────────────────────────▼──────────────────────────────────┐
│                      BACKEND (API)                          │
│  FastAPI (or Next.js) — orchestration, routing, storage     │
└──┬────────┬────────────┬────────────┬────────────┬──────────┘
   │        │            │            │            │
   ▼        ▼            ▼            ▼            ▼
┌──────┐ ┌────────┐ ┌──────────┐ ┌────────────┐ ┌──────────┐
│Trace │ │ Claim  │ │ Artifact │ │Verification│ │  Fix     │
│Ingest│→│Extract │→│Connectors│→│  Engine   │→│Generator │
└──────┘ └────────┘ └──────────┘ └────────────┘ └──────────┘
                                 │
                                 ▼
                          ┌──────────────┐
                          │Failure       │
                          │Classifier +  │
                          │Severity Eng. │
                          └──────────────┘
```

**Data flow:** Trace Ingestion → Claim Extractor → Artifact Connectors → Verification Engine → Failure Classifier → Severity Engine → Fix Generator → UI.

---

## 2. Component Boundaries

| Component | Responsibility | Notes |
|---|---|---|
| **Backend (API)** | HTTP routing, orchestration, storage, auth-less MVP | FastAPI (Python) or Next.js; SQLite |
| **Verification Core** | Deterministic claim-vs-artifact diffing; gap type + severity | Pure logic, no LLM; auditable |
| **Artifact Adapters** | Stripe, Git, Policy connectors; fetch real artifacts | Each implements a common `ArtifactAdapter` interface |
| **Claim Extractor** | Rules (80%) + LLM (20%) to pull claims from trace | Rules first; LLM for ambiguous/semantic |
| **Failure Classifier** | Maps (claim, reality, gap) → one of 6 failure types | Deterministic mapping table |
| **Severity Engine** | severity × blast radius → ranked failure modes | Deterministic scoring |
| **Fix Generator** | Suggested Fix / File / Prompt / Patch (preview) | LLM-assisted text; rules for file/line |
| **Frontend (UI)** | Single-page dashboard: failure modes, evidence, fixes, before/after | Minimal; no auth |
| **Demo Dataset** | 3 manufactured failures (A/B/C) + traces + artifacts | Reproducible local |

**Hard rule:** Verification Core is deterministic. LLM only summarizes and suggests; it never decides pass/fail.

---

## 3. Data Schemas

### Claim
```json
{
  "claim_id": "string (uuid)",
  "trace_id": "string",
  "agent": "string",
  "action": "string (e.g. issue_refund, send_email, apply_policy)",
  "asserted_outcome": "string (human-readable claim)",
  "claimed_value": "object (e.g. {amount: 5000, currency: usd, order_id: 4821})",
  "referenced_artifact": "string (id/pointer the agent cited)",
  "timestamp": "iso8601",
  "source_span": "string (trace span id / line)"
}
```

### Artifact
```json
{
  "artifact_id": "string (uuid)",
  "type": "enum: stripe_refund | git_diff | policy_doc",
  "source": "string (stripe/git/policy)",
  "fetched_at": "iso8601",
  "raw": "object (provider response / diff / doc content)",
  "normalized": "object (canonical fields for comparison)",
  "version": "string (policy version or commit hash, optional)"
}
```

### VerificationResult
```json
{
  "verification_id": "string (uuid)",
  "claim_id": "string",
  "artifact_id": "string (nullable)",
  "status": "enum: verified | mismatch | missing_artifact | error",
  "gap_type": "enum: none | missing | wrong | stale | partial | policy_mismatch | state_drift",
  "expected": "object",
  "actual": "object (nullable)",
  "evidence": "array of {source, pointer, snippet}",
  "confidence": "number (0-1)"
}
```

### FailureMode
```json
{
  "failure_mode_id": "string (uuid)",
  "name": "string (e.g. Wrong/missing refund)",
  "gap_type": "string",
  "severity": "number (1-5)",
  "blast_radius": "number (affected conversations)",
  "affected_claims": "array of claim_id",
  "root_cause": "string",
  "rank_score": "number"
}
```

### FixSuggestion
```json
{
  "fix_id": "string (uuid)",
  "failure_mode_id": "string",
  "suggested_fix": "string (human-readable)",
  "suggested_file": "string (path)",
  "suggested_line": "number (optional)",
  "suggested_prompt": "string (copy-paste for coding agent)",
  "suggested_patch": "string (unified diff, preview-only)",
  "confidence": "number (0-1)"
}
```

---

## 4. Artifact Adapters (interfaces)

Common interface:
```
ArtifactAdapter.fetch(claim) -> Artifact | None
ArtifactAdapter.normalize(artifact) -> normalized object
ArtifactAdapter.verify(claim, artifact) -> VerificationResult
```

- **StripeAdapter:** `GET /v1/refunds?charge=...` or `?payment_intent=...`; check refund `status` == succeeded and `amount` matches claim; returns MISSING if no refund object. Uses Stripe test mode keys.
- **GitAdapter:** `git diff --stat` / `git show <commit>` / `git diff HEAD`; checks claimed file appears in changed set with expected change. Uses local repo.
- **PolicyAdapter:** load latest versioned policy markdown from repo; compare referenced version vs latest; check claim's value against policy rule (e.g., refund window days). Returns STALE if referenced version != latest.

---

## 5. Detection Engine (80/20)

- **Rules (80%):** structured claim extraction from trace spans (regex/JSON path), deterministic artifact validators, gap-type mapping table, severity scoring. Fast, auditable, no hallucination.
- **LLM (20%):** semantic mismatch for ambiguous claims, root-cause summarization, suggested-fix text + prompt generation, patch preview.
- **Invariant:** pass/fail decision is always made by Verification Core (rules). LLM never overrides a verification result.

---

## 6. API Contracts (MVP)

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/traces` | Ingest a trace (JSON) → returns trace_id |
| GET | `/traces/{id}/claims` | List extracted claims for a trace |
| POST | `/verify` | Run verification over a trace → returns VerificationResults + FailureModes |
| GET | `/failures` | List ranked failure modes for a run |
| GET | `/failures/{id}` | Failure mode detail + evidence + fix suggestion |
| GET | `/runs/{id}/comparison` | Before/after failure counts |
| GET | `/health` | Health check |

All request/response bodies are JSON. No auth in MVP.

---

## 7. Build Order (9 steps)

1. **Demo dataset** — 3 manufactured failures (A/B/C) + traces + artifacts (Stripe test, git repo, policy docs).
2. **Claim schema** — implement Claim + trace ingestion.
3. **Verification engine** — core claim-vs-artifact diffing (deterministic).
4. **Stripe validator** — StripeAdapter.
5. **Policy validator** — PolicyAdapter.
6. **Git validator** — GitAdapter.
7. **Failure grouping** — classifier + severity engine + ranking.
8. **UI** — single-page dashboard: failure modes, evidence, fixes, before/after.
9. **Demo script** — 150s walkthrough rehearsal.

---

## 8. Risk Register

| # | Risk | Mitigation |
|---|---|---|
| 1 | Looks like LangSmith | Repeat: "We verify reality. We don't record traces." Category Collapse Test passes. |
| 2 | LLM hallucinated verification | Verification Core is deterministic; LLM only summarizes/suggests; never overrides pass/fail. |
| 3 | Too many integrations | Cap at Stripe + Git + Policy. No Slack/Jira/Salesforce/email providers. |
| 4 | Detection engine becomes research project | 80% rules / 20% LLM; rules-first; ship simple. |

---

## 9. Demo Script (locked, 150s)

0–20s Problem → 20–50s Failure → 50–90s Detection → 90–120s Fix → 120–150s Verification. (See Define Sprint 1 D5.)

---

## 10. Tech Stack Decision

- **Backend:** Python + FastAPI (lean; aligns with user's LLM-infra background and MCP/agent tooling). SQLite for storage.
- **Frontend:** Minimal React (single page) or server-rendered HTML; keep it tiny.
- **LLM:** OpenAI or Anthropic via API key; rules-first to minimize cost/latency.
- **Artifacts:** Stripe test mode, local git repo, versioned policy markdown in repo.
- **Trace format:** Simple JSON trace (OTel-like spans) + claim annotation; for demo, a captured trace file.
- **No auth, no multi-tenancy, no billing in MVP.**

Final tech choice confirmed in Build phase; this is the recommended default.

---

## 11. Next

System Design v1 complete → **Build** (follow Build Order). Do not build yet pending user go-ahead. No code written.
