# Stage 3.5 — Policy Connector (Complete)

**Date:** 2026-12-01
**Outcome:** Decision claims are now verified against normalized, versioned policy
artifacts. Policy drift is detected before customers discover it.

## Delivered

| Deliverable | Location |
|---|---|
| Policy connector (version / rule / decision engine) | `backend/connectors/policy.py` |
| Universal policy artifact model | `backend/connectors/policy_artifacts.py` |
| Markdown / JSON / YAML parser and normalization | `backend/connectors/policy_parser.py` |
| Versioned policy source | `backend/connectors/policy_source.py` |
| Connector spec | `docs/architecture/POLICY_CONNECTOR_SPEC.md` |
| Demo policy scenarios | `demo/scenarios/policy_{drift,wrong_decision,missing}/` |
| Golden truth | `demo/expected/policy_scenarios.json` |
| Format fixtures | `demo/policies/formats/refund_policy.{json,yaml}` |
| Missing-policy fixture | `demo/fixtures/policy_missing/policies/` |
| Tests | `tests/unit/test_policy_parser.py`, `tests/unit/test_policy_connector.py`, `tests/scenarios/test_policy_golden.py` |

## Verification pipeline

```
Policy claim
  -> fetch versioned documents (policy_v3.md, policy_v4.md, ...)
  -> parse + normalize into PolicyArtifact (metadata / rules / decisions)
  -> select active version (status, effective date, version number)
  -> check version -> rule -> decision -> completeness -> metadata
  -> ConnectorResult (status, reason_code, severity, evidence)
```

## Demo scenario results

| Scenario | Claim | Result |
|---|---|---|
| `policy_drift` | applied v3, 14-day window | `STALE` / `STALE_ARTIFACT` / `STALE_POLICY` / Critical (386 decisions affected) |
| `policy_wrong_decision` | v4, customer 20 days, denied | `FAILED` / `POLICY_MISMATCH` / `DECISION_MISMATCH` / Critical |
| `policy_missing` | policy validated, no documents | `FAILED` / `MISSING_ARTIFACT` / `MISSING_POLICY` / High |

The drift scenario runs end to end from `demo/traces/policy_drift.json` through
claim extraction, so it exercises the full ProofLoop workflow.

## Verification evidence

| Check | Command | Result |
|---|---|---|
| Lint | `python -m ruff check backend tests` | ✅ All checks passed |
| Tests | `python -m pytest` | ✅ 146 passed |
| Policy golden scenarios | `tests/scenarios/test_policy_golden.py` | ✅ 3/3 expected |
| Demo dataset | `python scripts/validate_demo.py` | ✅ OK (3 scenarios, 4 claim-level failures, 3 failure modes) |

## Acceptance criteria

- [x] Policy documents parsed successfully (Markdown, JSON, YAML)
- [x] Policy versions detected
- [x] Active version identified
- [x] Stale policies detected (`STALE` / `STALE_POLICY` / Critical)
- [x] Policy violations detected (`POLICY_VIOLATION` / Critical)
- [x] Wrong decisions detected (`DECISION_MISMATCH` / Critical)
- [x] Policy evidence generated (`policy_version`, `claim_version`, rules, decisions)
- [x] Critical severity assigned correctly
- [x] Demo scenarios pass
- [x] Policy Drift scenario produces the flagship ProofLoop workflow

## Notes / limits

- `MISSING_POLICY` is now `FAILED` / `MISSING_ARTIFACT` / High (previously
  `UNKNOWN`). A claim that asserts policy validation is false when no policy exists.
- Stale policy severity is **Critical** per the Stage 3.5 specification; the
  master-plan expectation in `demo/expected/expected_failures.json` was updated
  from High to Critical.
- Rule variance within 3 days is classified as `MINOR_RULE_VARIANCE` / Medium;
  larger variances are `RULE_MISMATCH` / Critical.
- The parser is conservative: documents with no version, rules or explicit policy
  metadata are rejected rather than treated as active policies.
- JSON/YAML support is a safe subset (no anchors, tags or multi-document streams).
- No PDF/Confluence/SharePoint ingestion and no legal/regulatory compliance.

## Next

Stage 3.6 — Git Connector (verify that claimed code changes actually exist).
