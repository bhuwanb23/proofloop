# Artifact Connector Framework

The reality access layer. It turns a structured claim into real-world evidence
without the verification engine knowing where that evidence came from.

```
Structured Claim
      |
      v
Connector Registry (capability routing)
      |
  +---+---------+
  v   v         v
Stripe Git    Policy
  |   |         |
  fetch -> normalize -> verify
      |
      v
ConnectorResult
```

## Contract (frozen for MVP)

Every connector implements four methods:

| Method | Question | Returns |
|---|---|---|
| `supports(claim)` | Can I verify this claim? | `bool` |
| `fetch(claim)` | What does reality currently say? | `RawEvidence \| None` |
| `normalize(raw, claim)` | How do we represent it consistently? | `NormalizedArtifact \| None` |
| `verify(claim, artifact)` | Does the evidence support the claim? | `ConnectorResult` |

`run(claim)` is a template method that executes fetch → normalize → verify and
isolates failures. It is the only entry point the registry calls.

## Universal artifact schema

```json
{
  "artifact_id": "re_123",
  "artifact_type": "refund",
  "source": "stripe",
  "status": "success",
  "evidence": { "found": true, "matched": { "...": "..." } },
  "metadata": { "ref": "artifacts/stripe_refund_object.json" },
  "captured_at": "2026-12-01T13:00:00Z"
}
```

## Verification result schema

```json
{
  "status": "FAILED",
  "failure_type": "MISSING_ARTIFACT",
  "reason": "Refund object not found in Stripe.",
  "claim_id": "claim_123",
  "artifact_id": null,
  "confidence": 0.98,
  "evidence": {},
  "reason_code": "MISSING_ARTIFACT",
  "severity": "Critical"
}
```

Every connector returns exactly these fields (enforced by
`tests/verification/test_connector_contract.py`).

## Registry

`ConnectorRegistry` routes by capability (`supports`), not by source branches:

| Claim action | Connector |
|---|---|
| `refund.execute`, `payment.capture`, `charge.create` | Stripe |
| `file.modify/create/delete`, `commit.create`, `bug.fix` | Git |
| `email.send`, `notification.send`, `message.send` | Git (committed sent log) |
| `policy.validate/apply/check` | Policy |

Unknown claims return `UNKNOWN` ("no connector supports…"). Adding a connector
requires `registry.register(...)` — no verification-engine change.

## Failure isolation

- `fetch` unreachable → `UNKNOWN`, pipeline continues.
- Any unexpected exception → `UNKNOWN`, never a crash.
- A connector that raises in `supports` is skipped during routing.
- `route_all` processes every claim independently.

## Connectors (MVP)

| Connector | Source | Notes |
|---|---|---|
| `StripeConnector` | `demo/artifacts/stripe_*.json` | Full financial engine; fixture or live test-mode source (see `STRIPE_CONNECTOR_SPEC.md`) |
| `GitConnector` | `demo/artifacts/git_repository.json`, a real working tree (`GIT_REPO_PATH`), `demo/repo-fixture/outbox/sent-log.json` | Full code-reality engine; fixture or read-only local git source (see `GIT_CONNECTOR_SPEC.md`) |
| `PolicyConnector` | `demo/policies/policy_v4.md` | Fixture-backed; Stage 3.5 adds full rule parsing |

## Test harness

`backend/connectors/testing.py` provides `ConnectorCase`, `build_claim`, and
`run_cases` so every connector is validated against the same suite.

Code: `backend/connectors/`.
