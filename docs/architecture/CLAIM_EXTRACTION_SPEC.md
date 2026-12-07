# Claim Extraction Specification (Stage 3.2)

Extracts structured, verification-ready claims from raw agent traces. Deterministic
80/20 rule-first extraction; no LLM participates in claim creation.

## Pipeline

```
Trace
  -> Preprocessing (text cleanup, clause splitting)
  -> Candidate detection (is_candidate)
  -> Classification (action verb -> ClaimAction)
  -> Entity extraction (regex + tool-call merge)
  -> Normalization
  -> Validation (required entities, schema)
  -> Deduplication + ordering
  -> ExtractionResult { claims, rejected }
```

Code: `backend/claim_intelligence/` (`pipeline.py`, `classification.py`,
`entity_extraction.py`, `normalization.py`, `validation.py`, `dedupe`).

## Universal model

```
StructuredClaim {
  claim_id, claim_type, category, actor, timestamp, status,
  confidence, entities, evidence, source_span, text
}
ExtractionResult { claims: [StructuredClaim], rejected: [RejectedClaim] }
```

- `claim_id`: deterministic `claim_{sha1(actor|run|span|action|text)[:12]}`.
- `claim_type`: normalized action, e.g. `refund.execute`, `policy.apply`.
- `category`: one of `refund`, `notification`, `policy_apply`, `file_change` (ClaimType).
- `status`: asserted status `success | failed | partial`.
- `confidence`: extraction confidence (0..1).

## Controlled vocabulary (ClaimAction)

Four categories only: **financial**, **communication**, **policy**, **code**.
System actions (deployment, database) are intentionally excluded from the MVP.

| Category | Actions |
|---|---|
| Financial | `refund.execute`, `payment.capture`, `payment.cancel`, `invoice.create`, `charge.create` |
| Communication | `email.send`, `notification.send`, `ticket.close`, `message.send` |
| Policy | `policy.validate`, `policy.apply`, `policy.check` |
| Code | `file.modify`, `file.create`, `file.delete`, `commit.create`, `bug.fix`, `pullrequest.create` |

## Required entities

| Action | Required (any-of group) |
|---|---|
| `refund.execute`, `payment.capture`, `charge.create` | `amount` |
| `email.send` | `recipient` |
| `notification.send` | `recipient` or `customer` |
| `ticket.close` | `ticket` |
| `policy.validate/apply/check` | `policy_version` or `window_days` |
| `file.modify/create/delete` | `file` |
| `commit.create` | `commit` |
| `bug.fix` | (none — Git connector resolves target) |

## Tool corroboration

Tools do not create claims on their own; they corroborate text claims and supply
missing entities (e.g. `stripe.refund.create` → `customer`, `amount`, `currency`).
Mapping lives in `TOOL_TO_ACTION` / `TOOL_ENTITY_KEYS`.

## Span handling

- Text spans: `assistant_message`, `message`, `output`, `response`.
- Tool spans: `tool_call`, `tool`.
- Claims are grouped by `(source_span, action)` and deduplicated deterministically.
- Output is sorted by source span order then claim type → byte-stable.

## Determinism

- No LLM in extraction.
- Deterministic IDs, no timestamps in results.
- Rejected candidates are reported separately with a reason, never silently dropped.

## API

`POST /api/v1/claims/extract` (or via `POST /api/v1/verify`, which runs extraction
internally). Returns `ExtractionResult`.

Code: `backend/claim_intelligence/`. Tests: `tests/unit/test_claim_intelligence*.py`,
`tests/scenarios/test_verification_golden.py`.
