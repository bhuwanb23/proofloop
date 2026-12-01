# DOMAIN_MODEL.md — ProofLoop v1

**Stage:** 1.2 — Domain Model
**Project:** ProofLoop — Reality Verification Layer for AI Systems (codename SilentFail)
**Status:** Defined (frozen for build). No code yet.

---

## 1. Principle

The domain model represents **reality**, not implementation. Business concepts first; database tables second.

Core chain:

```
VerificationRun
  └── Claim ──┐
  └── Artifact ┤
  └── VerificationResult (Claim × Artifact)
        └── FailureMode (grouped results)
              └── FixSuggestion
                    └── Reverification (new VerificationResult set)
```

---

## 2. Entities

### 2.1 VerificationRun

Represents one analysis session.

| Field | Type | Constraints | Notes |
|---|---|---|---|
| `run_id` | UUID | PK | |
| `name` | string | 1–120 chars | e.g. "Support agent — refund batch" |
| `timestamp` | ISO-8601 | required | created_at |
| `status` | enum | `created, extracting, verifying, completed, failed` | |
| `source` | enum | `upload, demo` | |
| `trace_ref` | string | required | storage key / filename |
| `metrics` | JSON | optional | claims_processed, failures_found, verified, impact_score |

**State machine:**
```
created → extracting → verifying → completed
                              └──→ failed
```

---

### 2.2 Claim

Represents an AI assertion.

| Field | Type | Constraints | Notes |
|---|---|---|---|
| `claim_id` | UUID | PK | |
| `run_id` | UUID | FK → VerificationRun | |
| `claim_type` | enum | `refund, notification, file_change, policy_apply, other` | |
| `text` | string | required | original natural-language claim |
| `normalized_action` | string | required | e.g. `refund.execute` |
| `source_span` | string | required | trace span id / line |
| `confidence` | float | 0.0–1.0 | extraction confidence |
| `payload` | JSON | optional | structured values (amount, currency, ids) |
| `status` | enum | `extracted, unclassified` | |

---

### 2.3 Artifact

Represents reality evidence.

| Field | Type | Constraints | Notes |
|---|---|---|---|
| `artifact_id` | UUID | PK | |
| `artifact_type` | enum | `stripe_refund, stripe_charge, git_diff, git_commit, policy_doc` | |
| `artifact_source` | enum | `stripe, git, policy` | |
| `artifact_data` | JSON | required | raw provider response / diff / doc |
| `normalized` | JSON | optional | canonical fields for comparison |
| `version` | string | optional | commit hash / policy version |
| `timestamp` | ISO-8601 | required | fetched_at |

---

### 2.4 VerificationResult

Represents the outcome of Claim vs Reality.

| Field | Type | Constraints | Notes |
|---|---|---|---|
| `result_id` | UUID | PK | |
| `run_id` | UUID | FK | |
| `claim_id` | UUID | FK → Claim | |
| `artifact_id` | UUID | FK → Artifact, nullable | null when artifact missing |
| `status` | enum | `VERIFIED, FAILED, PARTIAL, STALE, UNKNOWN` | |
| `gap_type` | enum | `none, missing, wrong, partial, policy_mismatch, state_drift, stale` | |
| `score` | float | 0.0–1.0 | match confidence (deterministic) |
| `reason` | string | required | human-readable explanation |
| `evidence` | JSON | required | list of pointers |

**Status semantics:**
- `VERIFIED` — claim matches reality.
- `FAILED` — claim contradicts or lacks reality.
- `PARTIAL` — reality exists but incomplete/pending.
- `STALE` — reality exists but outdated (e.g., old policy version).
- `UNKNOWN` — artifact source unreachable / undecidable.

---

### 2.5 FailureMode

Represents grouped failures.

| Field | Type | Constraints | Notes |
|---|---|---|---|
| `failure_id` | UUID | PK | |
| `run_id` | UUID | FK | |
| `category` | enum | 6-type taxonomy (below) | |
| `name` | string | required | display name |
| `severity` | enum | `Critical, High, Medium, Low` | band from score |
| `severity_score` | integer | 1–1000 | Impact × Frequency × Radius |
| `occurrences` | integer | ≥ 1 | affected claims |
| `impact_score` | integer | 1–10 | |
| `frequency` | integer | 1–10 | |
| `blast_radius` | integer | 1–10 | |
| `root_cause` | string | optional | LLM/rules summary |
| `affected_claim_ids` | JSON | array of UUID | |

**Failure taxonomy (locked, 6 types):**

| Category | Meaning |
|---|---|
| `MISSING_ARTIFACT` | No evidence exists. |
| `WRONG_ARTIFACT` | Evidence disagrees. |
| `PARTIAL_COMPLETION` | Only partly completed. |
| `POLICY_MISMATCH` | Policy violated. |
| `STATE_DRIFT` | Reality changed after the fact. |
| `STALE_ARTIFACT` | Outdated information. |

**Severity formula:** `score = impact × frequency × blast_radius` (each 1–10).
Bands: Critical ≥ 400, High 200–399, Medium 80–199, Low < 80.

---

### 2.6 FixSuggestion

| Field | Type | Constraints | Notes |
|---|---|---|---|
| `fix_id` | UUID | PK | |
| `failure_id` | UUID | FK → FailureMode | |
| `explanation` | string | required | why it failed |
| `file` | string | optional | suggested file path |
| `line` | integer | optional | suggested line |
| `prompt` | string | optional | copy-paste for coding agent |
| `patch` | string | optional | unified diff, preview only |
| `confidence` | float | 0.0–1.0 | |
| `applied` | boolean | default false | MVP: always false (no auto-apply) |

---

## 3. Relationships & ERD

```
VerificationRun (1)
   │
   ├──< Claim (N)
   ├──< Artifact (N)
   └──< VerificationResult (N)  ──> Claim (1)
                                ──> Artifact (0..1)
            │
            ▼
      FailureMode (N)  ── groups VerificationResult (N)
            │
            ▼
      FixSuggestion (N)
```

Cardinality summary:

| From | To | Cardinality |
|---|---|---|
| VerificationRun | Claim | 1 : N |
| VerificationRun | Artifact | 1 : N |
| VerificationRun | VerificationResult | 1 : N |
| Claim | VerificationResult | 1 : N |
| Artifact | VerificationResult | 1 : N (nullable) |
| FailureMode | VerificationResult | N : N (via affected_claim_ids) |
| FailureMode | FixSuggestion | 1 : N |

---

## 4. SQLite DDL (reference implementation)

```sql
PRAGMA foreign_keys = ON;

CREATE TABLE verification_run (
  run_id       TEXT PRIMARY KEY,
  name         TEXT NOT NULL,
  timestamp    TEXT NOT NULL,
  status       TEXT NOT NULL CHECK (status IN ('created','extracting','verifying','completed','failed')),
  source       TEXT NOT NULL CHECK (source IN ('upload','demo')),
  trace_ref    TEXT NOT NULL,
  metrics      TEXT
);

CREATE TABLE claim (
  claim_id         TEXT PRIMARY KEY,
  run_id           TEXT NOT NULL REFERENCES verification_run(run_id) ON DELETE CASCADE,
  claim_type       TEXT NOT NULL CHECK (claim_type IN ('refund','notification','file_change','policy_apply','other')),
  text             TEXT NOT NULL,
  normalized_action TEXT NOT NULL,
  source_span      TEXT NOT NULL,
  confidence       REAL NOT NULL DEFAULT 0,
  payload          TEXT,
  status           TEXT NOT NULL DEFAULT 'extracted' CHECK (status IN ('extracted','unclassified'))
);

CREATE TABLE artifact (
  artifact_id     TEXT PRIMARY KEY,
  artifact_type   TEXT NOT NULL CHECK (artifact_type IN ('stripe_refund','stripe_charge','git_diff','git_commit','policy_doc')),
  artifact_source TEXT NOT NULL CHECK (artifact_source IN ('stripe','git','policy')),
  artifact_data   TEXT NOT NULL,
  normalized      TEXT,
  version         TEXT,
  timestamp       TEXT NOT NULL
);

CREATE TABLE verification_result (
  result_id   TEXT PRIMARY KEY,
  run_id      TEXT NOT NULL REFERENCES verification_run(run_id) ON DELETE CASCADE,
  claim_id    TEXT NOT NULL REFERENCES claim(claim_id) ON DELETE CASCADE,
  artifact_id TEXT REFERENCES artifact(artifact_id) ON DELETE SET NULL,
  status      TEXT NOT NULL CHECK (status IN ('VERIFIED','FAILED','PARTIAL','STALE','UNKNOWN')),
  gap_type    TEXT NOT NULL CHECK (gap_type IN ('none','missing','wrong','partial','policy_mismatch','state_drift','stale')),
  score       REAL NOT NULL DEFAULT 0,
  reason      TEXT NOT NULL,
  evidence    TEXT NOT NULL
);

CREATE TABLE failure_mode (
  failure_id       TEXT PRIMARY KEY,
  run_id           TEXT NOT NULL REFERENCES verification_run(run_id) ON DELETE CASCADE,
  category         TEXT NOT NULL,
  name             TEXT NOT NULL,
  severity         TEXT NOT NULL CHECK (severity IN ('Critical','High','Medium','Low')),
  severity_score   INTEGER NOT NULL,
  occurrences      INTEGER NOT NULL,
  impact_score     INTEGER NOT NULL,
  frequency        INTEGER NOT NULL,
  blast_radius     INTEGER NOT NULL,
  root_cause       TEXT,
  affected_claim_ids TEXT NOT NULL
);

CREATE TABLE fix_suggestion (
  fix_id      TEXT PRIMARY KEY,
  failure_id  TEXT NOT NULL REFERENCES failure_mode(failure_id) ON DELETE CASCADE,
  explanation TEXT NOT NULL,
  file        TEXT,
  line        INTEGER,
  prompt      TEXT,
  patch       TEXT,
  confidence  REAL NOT NULL DEFAULT 0,
  applied     INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX idx_claim_run ON claim(run_id);
CREATE INDEX idx_result_run ON verification_result(run_id);
CREATE INDEX idx_failure_run ON failure_mode(run_id);
CREATE INDEX idx_fix_failure ON fix_suggestion(failure_id);
```

---

## 5. JSON Schemas (wire format)

### Claim
```json
{
  "$id": "Claim",
  "type": "object",
  "required": ["claim_id","run_id","claim_type","text","normalized_action","source_span","confidence"],
  "properties": {
    "claim_id": {"type":"string"},
    "run_id": {"type":"string"},
    "claim_type": {"enum":["refund","notification","file_change","policy_apply","other"]},
    "text": {"type":"string"},
    "normalized_action": {"type":"string"},
    "source_span": {"type":"string"},
    "confidence": {"type":"number","minimum":0,"maximum":1},
    "payload": {"type":"object"},
    "status": {"enum":["extracted","unclassified"]}
  }
}
```

### Artifact
```json
{
  "$id": "Artifact",
  "type": "object",
  "required": ["artifact_id","artifact_type","artifact_source","artifact_data","timestamp"],
  "properties": {
    "artifact_id": {"type":"string"},
    "artifact_type": {"enum":["stripe_refund","stripe_charge","git_diff","git_commit","policy_doc"]},
    "artifact_source": {"enum":["stripe","git","policy"]},
    "artifact_data": {"type":"object"},
    "normalized": {"type":"object"},
    "version": {"type":"string"},
    "timestamp": {"type":"string","format":"date-time"}
  }
}
```

### VerificationResult
```json
{
  "$id": "VerificationResult",
  "type": "object",
  "required": ["result_id","run_id","claim_id","status","gap_type","score","reason","evidence"],
  "properties": {
    "result_id": {"type":"string"},
    "run_id": {"type":"string"},
    "claim_id": {"type":"string"},
    "artifact_id": {"type":["string","null"]},
    "status": {"enum":["VERIFIED","FAILED","PARTIAL","STALE","UNKNOWN"]},
    "gap_type": {"enum":["none","missing","wrong","partial","policy_mismatch","state_drift","stale"]},
    "score": {"type":"number","minimum":0,"maximum":1},
    "reason": {"type":"string"},
    "evidence": {"type":"array","items":{"type":"object"}}
  }
}
```

### FailureMode
```json
{
  "$id": "FailureMode",
  "type": "object",
  "required": ["failure_id","run_id","category","name","severity","severity_score","occurrences","impact_score","frequency","blast_radius","affected_claim_ids"],
  "properties": {
    "failure_id": {"type":"string"},
    "run_id": {"type":"string"},
    "category": {"enum":["MISSING_ARTIFACT","WRONG_ARTIFACT","PARTIAL_COMPLETION","POLICY_MISMATCH","STATE_DRIFT","STALE_ARTIFACT"]},
    "name": {"type":"string"},
    "severity": {"enum":["Critical","High","Medium","Low"]},
    "severity_score": {"type":"integer"},
    "occurrences": {"type":"integer","minimum":1},
    "impact_score": {"type":"integer","minimum":1,"maximum":10},
    "frequency": {"type":"integer","minimum":1,"maximum":10},
    "blast_radius": {"type":"integer","minimum":1,"maximum":10},
    "root_cause": {"type":"string"},
    "affected_claim_ids": {"type":"array","items":{"type":"string"}}
  }
}
```

### FixSuggestion
```json
{
  "$id": "FixSuggestion",
  "type": "object",
  "required": ["fix_id","failure_id","explanation","confidence"],
  "properties": {
    "fix_id": {"type":"string"},
    "failure_id": {"type":"string"},
    "explanation": {"type":"string"},
    "file": {"type":"string"},
    "line": {"type":"integer"},
    "prompt": {"type":"string"},
    "patch": {"type":"string"},
    "confidence": {"type":"number","minimum":0,"maximum":1},
    "applied": {"type":"boolean","default":false}
  }
}
```

---

## 6. Domain Invariants

1. Every `VerificationResult` belongs to exactly one `Claim` and one `VerificationRun`.
2. A `FAILED` result must have `gap_type != none` and at least one evidence pointer.
3. `UNKNOWN` results must include a `reason` describing the unavailable source.
4. A `FailureMode` with `occurrences = n` must reference exactly `n` claim ids.
5. `severity_score` must equal `impact_score × frequency × blast_radius`.
6. `FixSuggestion.applied` is always `false` in MVP (no auto-apply).
7. Claims are immutable after extraction; corrections create new runs.
8. Artifacts are immutable; a changed reality creates a new artifact record.

---

## 7. Sample Records (demo Failure A — refund missing)

```json
// Claim
{
  "claim_id": "c-001",
  "run_id": "r-001",
  "claim_type": "refund",
  "text": "I've refunded $50 to customer 123.",
  "normalized_action": "refund.execute",
  "source_span": "span-17",
  "confidence": 0.94,
  "payload": {"amount": 50, "currency": "usd", "customer": "123"}
}

// VerificationResult
{
  "result_id": "vr-001",
  "run_id": "r-001",
  "claim_id": "c-001",
  "artifact_id": null,
  "status": "FAILED",
  "gap_type": "missing",
  "score": 0.0,
  "reason": "No refund object found for customer 123 in Stripe.",
  "evidence": [
    {"source":"trace","pointer":"span-17","snippet":"I've refunded $50..."},
    {"source":"stripe","pointer":"GET /v1/refunds?customer=123","snippet":"data: []"}
  ]
}

// FailureMode
{
  "failure_id": "fm-001",
  "run_id": "r-001",
  "category": "MISSING_ARTIFACT",
  "name": "Refund claimed but not issued",
  "severity": "Critical",
  "severity_score": 504,
  "occurrences": 1,
  "impact_score": 9,
  "frequency": 8,
  "blast_radius": 7,
  "root_cause": "Refund call failed silently; agent reported success.",
  "affected_claim_ids": ["c-001"]
}
```

---

## 8. Domain Exit Checklist

- [x] 6 entities defined with typed fields
- [x] Enums and statuses locked
- [x] Relationships + ERD defined
- [x] SQLite DDL provided
- [x] JSON wire schemas provided
- [x] Invariants defined
- [x] Sample records provided
