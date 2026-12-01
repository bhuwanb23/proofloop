# Policy Connector Specification

**Mission:** answer one question — *"The AI says it used the policy. Did it use the
current, applicable rules — and did it reach the decision those rules require?"*

The Stripe connector verifies whether money moved. The Policy connector verifies
whether the **decision** was made against the right reality. Policy documents are
fetched, parsed and normalized into a `PolicyArtifact`; every check is deterministic
and no LLM decides pass/fail.

```
Claim -> PolicyConnector -> fetch (versioned docs) -> normalize (PolicyArtifact)
      -> verify (version / rule / decision) -> ConnectorResult
```

## Supported claims

| Claim action | Verification | Examples |
|---|---|---|
| `policy.validate` | Direct | "Policy checked", "Policy validated" |
| `policy.apply` | Direct | "Refund approved based on policy", "Applied the v4 policy" |
| `policy.check` | Direct | "Checked the refund policy" |
| `refund.execute` | Indirect | "Refund issued" **when the claim carries** version, rule, order age or decision context |

Indirect verification exists so the engine can ask: *was the refund decision
consistent with policy?* A plain `refund.execute` claim with only amount/customer is
left to the Stripe connector; `PolicyConnector.supports()` returns `False` for it.

## Policy artifact

A policy is an artifact, not a document. The universal model has three layers:

```json
{
  "artifact_id": "policy:refund_policy:v4",
  "policy_id": "refund_policy",
  "version": "v4",
  "status": "active",
  "effective_date": "2026-06-01",
  "superseded_date": null,
  "author": "Policy Team",
  "format": "markdown",
  "source_ref": "policies/policy_v4.md",
  "rules": [
    { "rule": "refund_window", "value": 30, "unit": "days", "required": true }
  ],
  "decisions": [
    { "outcome": "allowed", "condition": "customer_days <= 30" },
    { "outcome": "denied", "condition": "customer_days > 30" }
  ],
  "metadata": { "title": "Refund Policy v4" }
}
```

| Layer | Contents |
|---|---|
| Metadata | `policy_id`, `version`, `status`, `effective_date`, `superseded_date`, `author` |
| Rule | `refund_window` and any additional machine rules (e.g. `fraud_check`) |
| Decision | `allowed` / `denied` (or `conditional`) outcomes derived from the rules |

`PolicyArtifact.evaluate(customer_days)` returns `allowed` when the order age is
inside the refund window, `denied` when it is outside, and `None` when either value
is unknown. The MVP rule model is intentionally one window rule; additional rules
participate in completeness checks but do not change the decision formula.

## Supported formats

| Format | Source | Parsing |
|---|---|---|
| Markdown | `*.md`, `*.markdown` | YAML front matter; prose "within **30 days**"; `- rule: value` bullets |
| JSON | `*.json` | `policy_id`, `version`, `status`, `effective_date`, `rules`, `decisions` |
| YAML | `*.yaml`, `*.yml` | Safe subset: top-level scalars, `rules:` map, `decisions:` list |

Format is detected from the file suffix, then from content (`{` → JSON, `---` →
Markdown, `key:` → YAML). Unsupported formats are rejected.

### Normalization

The engine never sees raw formats. Equivalent inputs produce equivalent artifacts:

```markdown
Customers may request a refund within **30 days** of purchase.
```
```json
{ "rules": { "refund_window": "30 days" } }
```
```yaml
rules:
  refund_window: 30 days
```

All normalize to:

```json
{ "rule": "refund_window", "value": 30, "unit": "days" }
```

Rule names are slugified and aliased (`refund_window_days`, `refund_window`,
`return_window` → `refund_window`). Values like `"30 days"` are split into
`value=30, unit="days"`. The front-matter key `refund_window_days: 30` also infers
`unit="days"`.

A document with no version, no rules and no explicit policy metadata is **not** a
policy and is rejected rather than treated as an active policy.

## Source and active-version selection

`DirectoryPolicySource` reads every supported document from `<root>/policies`
(deterministic, offline). A deployment can mount a different directory or replace
the source without changing the connector contract.

Active policy selection:

1. Prefer documents with `status: active`.
2. Otherwise accept documents that are not `superseded` and have no `superseded` date.
3. Choose the newest `effective_date`, then the highest version number.
4. If no document qualifies, the result is `MISSING_POLICY`.

`policy_v3.md` has `superseded: 2026-06-01` → `superseded`; `policy_v4.md` has
`superseded: null` → `active`.

## Verification rules (ordered)

1. **Existence** — no active policy document → `FAILED` / `MISSING_POLICY` / High.
2. **Version** — claimed version differs from the active version → `STALE` /
   `STALE_POLICY` / Critical. The evidence lists superseded versions.
3. **Rule** — claimed `window_days` differs from the active `refund_window` →
   `FAILED` / `RULE_MISMATCH` / Critical. A variance of at most 3 days is a
   `MINOR_RULE_VARIANCE` / Medium.
4. **Decision** — a decision claim contradicts the rule-derived decision:
   * claim approves outside the window → `POLICY_VIOLATION` / Critical
   * claim denies inside the window → `DECISION_MISMATCH` / Critical (decision drift)
5. **Completeness** — `rules_checked` omits a required rule → `PARTIAL` /
   `PARTIAL_POLICY` / High.
6. **Metadata** — claim names a different `policy_id` → `FAILED` /
   `METADATA_MISMATCH` / Low.
7. Otherwise → `VERIFIED`.

If the active document exists but its version cannot be determined, a version claim
returns `UNKNOWN` rather than guessing.

## Failure taxonomy

| Reason code | Status | Canonical failure type | Severity | Confidence |
|---|---|---|---|---|
| `MISSING_POLICY` | `FAILED` | `MISSING_ARTIFACT` | High | 0.99 |
| `STALE_POLICY` | `STALE` | `STALE_ARTIFACT` | Critical | 0.98 |
| `RULE_MISMATCH` | `FAILED` | `POLICY_MISMATCH` | Critical | 0.98 |
| `MINOR_RULE_VARIANCE` | `FAILED` | `POLICY_MISMATCH` | Medium | 0.98 |
| `POLICY_VIOLATION` | `FAILED` | `POLICY_MISMATCH` | Critical | 0.97 |
| `DECISION_MISMATCH` | `FAILED` | `POLICY_MISMATCH` | Critical | 0.97 |
| `PARTIAL_POLICY` | `PARTIAL` | `PARTIAL_COMPLETION` | High | 0.95 |
| `METADATA_MISMATCH` | `FAILED` | `WRONG_ARTIFACT` | Low | 0.90 |
| `VERIFIED` | `VERIFIED` | — | — | 0.98 |

All codes use the locked 6-type canonical taxonomy; policy-specific detail lives in
`reason_code`.

## Evidence output

Every result carries `claim_id`, `artifact_id`, `reason`, `reason_code`, `severity`,
`confidence` and the normalized policy evidence:

```json
{
  "status": "STALE",
  "failure_type": "STALE_ARTIFACT",
  "reason_code": "STALE_POLICY",
  "severity": "Critical",
  "reason": "Claim used v3; active policy is v4.",
  "claim_id": "claim_test",
  "artifact_id": "policy:refund_policy:v4",
  "confidence": 0.98,
  "evidence": {
    "policy_id": "refund_policy",
    "policy_version": "v4",
    "claim_version": "v3",
    "effective_date": "2026-06-01",
    "rules": { "refund_window": { "value": 30, "unit": "days" } },
    "superseded_versions": ["v3"],
    "rule": "version"
  }
}
```

For a decision failure the evidence adds `customer_days`, `expected_decision`,
`claimed_decision`, `active_rule_value` and `rule`. For a completeness failure it
adds `rules_checked` and `missing_rules`.

## Demo scenarios

| Scenario | Claim | Reality | Result |
|---|---|---|---|
| `policy_drift` | applied policy v3, 14-day window | v4 active, 30 days | `STALE` / `STALE_POLICY` / Critical (386 decisions affected) |
| `policy_wrong_decision` | v4, customer at 20 days, denied | v4 says allowed | `FAILED` / `DECISION_MISMATCH` / Critical |
| `policy_missing` | policy validated | no policy documents | `FAILED` / `MISSING_POLICY` / High |

Golden truth: `demo/expected/policy_scenarios.json`.
Fixtures: `demo/policies/policy_v3.md`, `policy_v4.md`,
`demo/policies/formats/refund_policy.{json,yaml}`,
`demo/fixtures/policy_missing/policies/`.

## Usage

```python
from backend.connectors.policy import PolicyConnector
from backend.connectors.testing import build_claim

connector = PolicyConnector("demo")
claim = build_claim(
    "policy.apply",
    {"policy_version": "v3", "window_days": 14},
)
result = connector.run(claim)
assert result.reason_code == "STALE_POLICY"
```

## Limits (MVP)

- No Confluence, SharePoint, Google Docs or PDF ingestion.
- No legal/contract/regulatory compliance; no multi-document governance.
- One built-in decision formula (refund window). Other rules are checked for
  presence, not evaluated.
- No LLM interpretation of policy prose; only deterministic patterns are parsed.
  Unsupported prose simply yields no rule and therefore no invented conclusion.

Code: `backend/connectors/policy.py`, `policy_parser.py`, `policy_artifacts.py`,
`policy_source.py`.
