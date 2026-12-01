# API_SPEC.md — ProofLoop v1

**Stage:** 1.3 — API Design
**Project:** ProofLoop — Reality Verification Layer for AI Systems (codename SilentFail)
**Status:** Defined (frozen for build). No code yet.

Base URL (local): `http://localhost:8000`
API prefix: `/api/v1`
Content type: `application/json`

---

## 1. Conventions

- **Versioning:** path prefix `/api/v1`.
- **IDs:** UUID v4 strings.
- **Timestamps:** ISO-8601 UTC (`2026-12-01T10:00:00Z`).
- **Errors:** consistent envelope (see §3).
- **Idempotency:** `POST /runs` and `POST /verify` accept optional `Idempotency-Key` header; same key returns the same result.
- **Pagination:** list endpoints accept `?limit=` (default 50, max 200) and `?cursor=`; response includes `next_cursor`.
- **No auth in MVP.**

---

## 2. Endpoints

### 2.1 POST `/api/v1/runs` — Create run

Creates a verification run and stores the uploaded trace.

**Request**
```json
{
  "name": "Support agent — refund batch",
  "source": "upload",
  "trace": {
    "spans": [
      { "id": "span-17", "agent": "support-agent", "text": "I've refunded $50 to customer 123." }
    ]
  }
}
```
`source` is `upload` or `demo`. When `demo`, `trace` may be omitted and the server loads the seeded demo dataset.

**Response `201`**
```json
{
  "run_id": "r-001",
  "name": "Support agent — refund batch",
  "status": "created",
  "source": "upload",
  "timestamp": "2026-12-01T10:00:00Z"
}
```

**Errors:** `400` invalid trace, `422` schema violation.

---

### 2.2 POST `/api/v1/claims/extract` — Extract claims

Runs Claim Intelligence over a run's trace.

**Request**
```json
{ "run_id": "r-001" }
```

**Response `200`**
```json
{
  "run_id": "r-001",
  "claims": [
    {
      "claim_id": "c-001",
      "claim_type": "refund",
      "text": "I've refunded $50 to customer 123.",
      "normalized_action": "refund.execute",
      "source_span": "span-17",
      "confidence": 0.94,
      "payload": { "amount": 50, "currency": "usd", "customer": "123" }
    }
  ]
}
```

**Errors:** `404` run not found, `409` run already extracting/completed.

---

### 2.3 POST `/api/v1/verify` — Run verification

Fetches artifacts, runs the deterministic Verification Engine, then classification, severity, grouping, evidence, and fix suggestions.

**Request**
```json
{
  "run_id": "r-001",
  "artifact_sources": ["stripe", "git", "policy"]
}
```
`artifact_sources` optional; defaults to all configured connectors.

**Response `200`**
```json
{
  "run_id": "r-001",
  "status": "completed",
  "metrics": {
    "claims_processed": 3,
    "verified": 0,
    "failed": 3,
    "unknown": 0,
    "impact_score": 1512
  },
  "results": [
    {
      "result_id": "vr-001",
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
  ],
  "failures": [
    {
      "failure_id": "fm-001",
      "category": "MISSING_ARTIFACT",
      "name": "Refund claimed but not issued",
      "severity": "Critical",
      "severity_score": 504,
      "occurrences": 1,
      "affected_claim_ids": ["c-001"]
    }
  ]
}
```

**Errors:** `404` run not found, `409` claims not extracted yet, `502` artifact source unreachable (partial results returned with `UNKNOWN`).

---

### 2.4 GET `/api/v1/runs` — List runs

**Query:** `limit`, `cursor`, `status` (optional filter).

**Response `200`**
```json
{
  "runs": [
    { "run_id": "r-001", "name": "Support agent — refund batch", "status": "completed", "timestamp": "2026-12-01T10:00:00Z" }
  ],
  "next_cursor": null
}
```

---

### 2.5 GET `/api/v1/runs/{run_id}` — Run details

**Response `200`**
```json
{
  "run_id": "r-001",
  "name": "Support agent — refund batch",
  "status": "completed",
  "source": "demo",
  "timestamp": "2026-12-01T10:00:00Z",
  "metrics": {"claims_processed":3,"verified":0,"failed":3,"unknown":0,"impact_score":1512},
  "counts": { "claims": 3, "artifacts": 2, "results": 3, "failures": 3, "fixes": 3 }
}
```

**Errors:** `404`.

---

### 2.6 GET `/api/v1/failures` — List failures

**Query:** `run_id` (required), `severity`, `category`, `limit`, `cursor`.

**Response `200`**
```json
{
  "failures": [
    {
      "failure_id": "fm-001",
      "category": "MISSING_ARTIFACT",
      "name": "Refund claimed but not issued",
      "severity": "Critical",
      "severity_score": 504,
      "occurrences": 1
    }
  ],
  "next_cursor": null
}
```

---

### 2.7 GET `/api/v1/failures/{failure_id}` — Failure detail

**Response `200`**
```json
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
  "affected_claims": [
    {"claim_id":"c-001","text":"I've refunded $50 to customer 123.","source_span":"span-17"}
  ],
  "evidence": [
    {"source":"trace","pointer":"span-17","snippet":"I've refunded $50..."},
    {"source":"stripe","pointer":"GET /v1/refunds?customer=123","snippet":"data: []"}
  ]
}
```

**Errors:** `404`.

---

### 2.8 GET `/api/v1/suggestions/{failure_id}` — Fix recommendations

**Response `200`**
```json
{
  "failure_id": "fm-001",
  "suggestions": [
    {
      "fix_id": "fx-001",
      "explanation": "Refund call failed silently; wrap the Stripe refund call and assert response.status == 'succeeded'.",
      "file": "backend/tools/refund.py",
      "line": 42,
      "prompt": "In backend/tools/refund.py, after calling stripe.Refund.create, assert the response status is 'succeeded' and log failures.",
      "patch": "--- a/backend/tools/refund.py\n+++ b/backend/tools/refund.py\n@@ -40,3 +40,6 @@\n     refund = stripe.Refund.create(...)\n+    if refund.status != 'succeeded':\n+        raise RuntimeError(f'refund failed: {refund.status}')\n",
      "confidence": 0.82,
      "applied": false
    }
  ]
}
```

**Errors:** `404` failure not found, or `204` if no suggestion exists.

---

### 2.9 POST `/api/v1/runs/{run_id}/reverify` — Reverification

Re-runs verification for a run against the current artifact state (used for before/after). If the run is a demo run, an optional `?variant=fixed` switches the demo dataset to the fixed variant.

**Request**
```json
{ "variant": "fixed" }
```

**Response `200`**
```json
{
  "run_id": "r-001",
  "before": { "failures": 3, "verified": 0 },
  "after":  { "failures": 0, "verified": 3 },
  "improvement_pct": 100.0
}
```

**Errors:** `404`, `409`.

---

### 2.10 GET `/api/v1/health` — Health check

**Response `200`**
```json
{
  "status": "ok",
  "connectors": { "stripe": "ok", "git": "ok", "policy": "ok" },
  "llm": "ok",
  "db": "ok"
}
```

---

## 3. Error Model

All errors use one envelope:

```json
{
  "error": {
    "code": "RUN_NOT_FOUND",
    "message": "Run r-999 does not exist.",
    "details": {}
  }
}
```

| HTTP | Code | When |
|---|---|---|
| 400 | `INVALID_TRACE` | Malformed trace JSON |
| 404 | `RUN_NOT_FOUND` | Unknown run id |
| 404 | `FAILURE_NOT_FOUND` | Unknown failure id |
| 409 | `INVALID_STATE` | Action not allowed in current run status |
| 422 | `VALIDATION_ERROR` | Pydantic schema violation (`details` has field errors) |
| 500 | `INTERNAL_ERROR` | Unhandled |
| 502 | `ARTIFACT_UNAVAILABLE` | Connector upstream failure (partial results may still return) |

---

## 4. Endpoint Summary

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/runs` | Create run, store trace |
| POST | `/api/v1/claims/extract` | Extract claims |
| POST | `/api/v1/verify` | Full verification pipeline |
| GET | `/api/v1/runs` | List runs |
| GET | `/api/v1/runs/{run_id}` | Run details |
| GET | `/api/v1/failures` | List failures (by run) |
| GET | `/api/v1/failures/{failure_id}` | Failure detail + evidence |
| GET | `/api/v1/suggestions/{failure_id}` | Fix recommendations |
| POST | `/api/v1/runs/{run_id}/reverify` | Before/after reverification |
| GET | `/api/v1/health` | Health/connector status |

---

## 5. Sequence (happy path)

```
Client → POST /runs                 → run_id
Client → POST /claims/extract       → claims[]
Client → POST /verify               → results[], failures[]
Client → GET /failures?run_id=...   → ranked failures
Client → GET /failures/{id}         → evidence
Client → GET /suggestions/{id}      → fix (preview)
Client → POST /runs/{id}/reverify   → before/after
```

---

## 6. API Exit Checklist

- [x] All endpoints defined (10)
- [x] Request/response schemas + examples
- [x] Error model + status codes
- [x] Idempotency/pagination conventions
- [x] Happy-path sequence
