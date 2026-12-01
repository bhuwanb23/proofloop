# Stage 1 — Product Design (Architecture Definition Phase)

**Project:** ProofLoop — Reality Verification Layer for AI Systems (codename SilentFail)
**Parent plan:** `hackathon/plans/PROOFLOOP_MASTER_PLAN_V1.md`
**Status:** Defined. Not yet built. No coding yet.

> This is the most important engineering stage of the entire project.
>
> Most hackathon teams spend: 2 days ideating, 12 days coding.
> The best teams spend: 4 days designing, 8 days coding.
> Because architecture errors are exponentially more expensive than implementation errors.

At the end of Stage 1, a new engineer should be able to join the project and understand:

- what exists
- why it exists
- how components communicate
- what data flows through the system
- what is in scope
- what is out of scope
- what to build first
- how success is measured

**No coding yet.**

---

## Stage 1 Architecture Philosophy

ProofLoop is NOT:

- Observability Platform
- Tracing Platform
- Agent Runtime
- LLM Gateway
- Monitoring Dashboard

ProofLoop IS:

- **Reality Verification Engine**

Everything must revolve around:

```
Claim → Artifact → Verification → Failure → Fix → Reverification
```

If any component doesn't help this loop, it should not exist.

---

# 1.1 SYSTEM_ARCHITECTURE.md

## Architectural Goal

Convert **AI Claim** into **Verified Reality** with **Evidence**, **Severity**, **Fix Suggestion**.

## High-Level System

```
┌────────────────────┐
│       Frontend     │
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│     API Layer      │
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│ Verification Core  │
└─────────┬──────────┘
          │
   ┌──────┼────────┐
   ▼      ▼        ▼
Claims Artifacts  LLM
   ▼      ▼        ▼
┌────────────────────┐
│ Failure Engine     │
└─────────┬──────────┘
          │
          ▼
┌────────────────────┐
│ Remediation Engine │
└────────────────────┘
```

## Component 1 — Frontend Layer

**Purpose:** Visualize verification results.
**Not:** analytics. **Not:** observability. **Not:** monitoring. Only verification.

Responsibilities:

- **Upload Run** — Accept JSON trace.
- **Verification Results** — Display: Verified Claims, Failed Claims, Unknown Claims.
- **Failure Group View** — Display: Policy Drift, Missing Artifact, Wrong Artifact.
- **Fix View** — Display: Root Cause, Suggested Fix, Patch Preview.
- **Comparison View** — Display: Before Fix, After Fix.

Technology: Next.js, React, Tailwind, shadcn/ui.
Reason: Fast hackathon delivery.

## Component 2 — API Layer

**Purpose:** Boundary between UI and engine.

Responsibilities:

- Request Validation
- Authentication (future)
- Response Formatting
- Job Coordination

**Not responsible for:** Verification Logic.

Technology: FastAPI.
Reason: Fast development, strong typing, easy AI integrations.

## Component 3 — Claim Intelligence Layer

**Purpose:** Extract claims from agent outputs.

Input:
```json
{ "trace": "..." }
```

Output:
```json
{ "claim_type": "refund", "amount": 50, "customer": "123" }
```

Responsibilities:

- **Claim Detection** — Examples: Refund issued, Email sent, File updated, Policy applied.
- **Claim Classification** — Map: Natural Language → Structured Action.
- **Claim Normalization** — Convert "Refunded customer" and "I issued a refund" → `refund.execute`.

## Component 4 — Artifact Connector Layer

Core verification source.
**Purpose:** Fetch reality.

### Connector A — Stripe Connector
Verifies: Refund, Charge, Payment.
Returns:
```json
{ "status": "succeeded", "amount": 50 }
```

### Connector B — Git Connector
Verifies: Commit, Change, Modification.
Returns: File List, Diff, Commit.

### Connector C — Policy Connector
Verifies: Policy Version, Rules.
Returns: Version, Rule Set.

**Future:** Database, Webhooks, Email, Slack, CRM. **Not MVP.**

## Component 5 — Verification Engine

This is the product. The moat. The heart.

Input: Claim, Artifact.
Output: Verified, Failed, Partial, Stale.

Verification Logic example:
- Claim: Refund completed
- Artifact: No refund found
- Output: Failed

## Component 6 — Failure Classification Engine

**Purpose:** Convert mismatches into understandable failures.

Taxonomy:

- **Missing Artifact** — No evidence exists.
- **Wrong Artifact** — Evidence disagrees.
- **Partial Completion** — Only partly completed.
- **Policy Mismatch** — Policy violated.
- **State Drift** — Reality changed.
- **Stale Artifact** — Outdated information.

## Component 7 — Severity Engine

**Purpose:** Prioritize.

Without prioritization: 1000 failures = useless.

Score Formula:

```
Severity Score = Impact × Frequency × Blast Radius
```

Sample:
- Policy drift: Impact 9 × Frequency 8 × Radius 7 = **504**

Output: Critical, High, Medium, Low.

## Component 8 — Failure Grouping Engine

**Purpose:** Prevent dashboard spam.

Without grouping: 386 independent failures.
With grouping: Policy Drift — 386 affected.

Much more useful.

## Component 9 — Evidence Engine

**Purpose:** Prove findings.

Shows:

- **Claim** — What AI said.
- **Artifact** — What reality says.
- **Gap** — Difference.
- **Supporting Evidence** — Proof.

This is critical. No proof = no trust.

## Component 10 — Remediation Engine

**Purpose:** Suggest fix. **Not apply fix.** Important distinction.

Outputs:

- **Root Cause** — Example: Policy v3 cached.
- **Suggested File** — `policy_loader.py`
- **Suggested Prompt** — "Ask Claude Code..."
- **Suggested Patch** — Unified diff. **Preview only.**

## Component 11 — Reverification Engine

Unique differentiator.

Most systems stop here: Detect.
ProofLoop continues: Detect → Fix → Verify Fix.

Output:
- Before: 386
- After: 16
- Improvement: 95.8%

## Data Flow

```
Trace Upload
        │
        ▼
Claim Extraction
        │
        ▼
Artifact Retrieval
        │
        ▼
Verification
        │
        ▼
Failure Classification
        │
        ▼
Severity Ranking
        │
        ▼
Evidence Generation
        │
        ▼
Fix Suggestions
        │
        ▼
Reverification
        │
        ▼
UI
```

---

# 1.2 DOMAIN_MODEL.md

The domain model must represent reality. Not implementation. Not database tables first. **Business concepts first.**

## Entity 1 — VerificationRun

Represents: One analysis session.

Fields:
- Run ID
- Name
- Timestamp
- Status
- Source

## Entity 2 — Claim

Represents: AI assertion.

Fields:
- Claim ID
- Run ID
- Claim Type
- Text
- Source Span
- Confidence

## Entity 3 — Artifact

Represents: Reality evidence.

Fields:
- Artifact ID
- Artifact Type
- Artifact Source
- Artifact Data
- Timestamp

## Entity 4 — VerificationResult

Represents: Claim vs Reality outcome.

Fields:
- Result ID
- Claim ID
- Artifact ID
- Status
- Score
- Reason

Statuses: `VERIFIED`, `FAILED`, `PARTIAL`, `STALE`, `UNKNOWN`.

## Entity 5 — FailureMode

Represents: Grouped failures.

Fields:
- Failure ID
- Category
- Severity
- Occurrences
- Impact Score

## Entity 6 — FixSuggestion

Fields:
- Fix ID
- Failure ID
- Explanation
- File
- Prompt
- Patch
- Confidence

## ERD

```
Run
 │
 ├── Claims
 │
 ├── Artifacts
 │
 └── Verification Results
            │
            ▼
      Failure Modes
            │
            ▼
      Fix Suggestions
```

---

# 1.3 API_SPEC.md

Keep APIs minimal.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/runs` | Create run. |
| POST | `/claims/extract` | Extract claims. Returns `{ "claims": [] }`. |
| POST | `/verify` | Run verification. |
| GET | `/runs` | List runs. |
| GET | `/runs/{id}` | Run details. |
| GET | `/failures` | Failures. |
| GET | `/failures/{id}` | Failure detail. |
| GET | `/suggestions/{id}` | Fix recommendations. |

---

# 1.4 UX_SPEC.md

This stage is often ignored and then kills demos. **Design for judges. Not engineers.**

## Screen 1 — Upload Run

Goal: Start verification.

Actions:
- Upload Trace
- Select Demo Dataset
- Run Verification

## Screen 2 — Verification Results

Shows:
- Claims Processed
- Failures Found
- Verified Claims
- Impact Score

Hero section.

## Screen 3 — Failure Mode View

Shows:
- Failure Name
- Occurrences
- Severity
- Impact
- Evidence

**Most important page.**

## Screen 4 — Fix Suggestion View

Shows:
- Root Cause
- Suggested File
- Suggested Prompt
- Suggested Patch

Judge needs instant understanding.

## Screen 5 — Before/After View

**The winning screen.**

Shows:
- Failures Before
- Failures After

```
386
 ↓
16
```

This is the "wow" moment.

---

# Stage 1 Exit Criteria

You cannot proceed to coding until all below are frozen:

- ✅ Architecture defined
- ✅ Domain entities defined
- ✅ Data flow defined
- ✅ APIs defined
- ✅ Screens defined
- ✅ Verification sources locked
- ✅ Failure taxonomy locked
- ✅ MVP scope locked
- ✅ Demo flow locked

Once these are fixed, Stage 1 Product Design is complete and the next stage becomes **Stage 2 Sprint Planning**, followed by **Stage 3 Core Engine Development**.
