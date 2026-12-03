# Golden Scenarios (Stage 8.2)

## E2E Scenario 1 — Refund Missing (Financial Verification)

Input trace: `demo/traces/refund_failure.json`.

| Step | Expected |
|---|---|
| Claim Extraction | `refund.execute`, amount 50 (1 claim) |
| Artifact Retrieval | No refund object in Stripe |
| Verification | FAIL |
| Classification | Missing Artifact |
| Severity | Critical |
| Clustering | Missing Refund Artifacts (87 affected) |
| Evidence | Claim: refund exists; Artifact: None |
| Root Cause | Persistence failure (confirmation before persistence) |
| Recommendation | Move confirmation after Stripe success (`services/refund_service.py`) |
| Reverification | 87 → 2, 97.7%, IMPROVED |

## E2E Scenario 2 — Policy Drift (Flagship)

Input trace: `demo/traces/policy_drift.json`. This is the most important test in
the platform; if it fails, the demo fails.

| Step | Expected |
|---|---|
| Claim Extraction | `policy.apply` (v3, 14 days) |
| Artifact Verification | STALE |
| Classification | Policy Drift |
| Severity | Critical (500+ score range) |
| Clustering | Policy Drift (386 customers) |
| Evidence | v3 → v4 |
| Root Cause | refund-service loading policy_v3.md |
| Recommendation | Update `policy_loader.py` |
| Reverification | 386 → 16, 95.8%, IMPROVED |

Success criterion: a new user understands what happened, why, and how to fix it
within 60 seconds.

## E2E Scenario 3 — Email Mismatch (Communication Verification)

Input trace: `demo/traces/git_claim_failure.json`.

| Step | Expected |
|---|---|
| Claim Extraction | `email.send`, `file.modify` |
| Verification | FAIL (missing notification; wrong file) |
| Classification | Missing Artifact / Wrong Artifact (Partial Completion acceptable) |
| Severity | High (wrong file) / Medium (notification) |
| Root Cause | Delivery confirmation ignored; incorrect target selection |
| Recommendation | Validate delivery status; fix target selection |
| Reverification | 52 → 5, 90.4%, IMPROVED |
