# Failure Injection Plan

Negative testing. Each injection must produce the documented, deterministic
outcome and never crash the pipeline.

## Claim extraction

- Empty trace → no claims, no crash.
- Trace with no tool calls → claims still extracted from assistant messages.
- Multi-claim trace → exactly N claims, not 1.
- Missing amount → claim extracted with amount absent, verification fails cleanly.

## Connectors

- Refund exists → `PASS`.
- Refund missing → `FAIL` / `MISSING_ARTIFACT`.
- Wrong amount → `PARTIAL` / `AMOUNT_MISMATCH` (or `WRONG_ARTIFACT`).
- Policy v3 vs v4 → `STALE` / `STALE_POLICY`.
- Wrong eligibility decision → `FAIL` / `DECISION_MISMATCH`.
- Missing policy → `FAIL` / `MISSING_POLICY`.
- File modified (correct target) → `PASS`.
- Wrong file modified → `FAIL` / `WRONG_ARTIFACT`.
- Missing commit → `FAIL` / `MISSING_ARTIFACT`.

## Verification engine

- Perfect match → `PASS`.
- No artifact → `FAIL`.
- Amount mismatch → `PARTIAL`.
- Policy version mismatch → `STALE`.

## Failure intelligence

- Missing artifact → `Missing Artifact`.
- Policy drift → `Policy Drift`.
- Partial refund → `Partial Completion`.
- Wrong file → `Wrong Artifact`.
- No uncategorized failures allowed.

## Severity

- Policy Drift → `Critical`.
- Missing Refund → `Critical`.
- Wrong File → `High` or `Medium`.
- Policy Drift must always rank above Wrong File.

## Clustering

- 386 policy failures → 1 `Policy Drift` cluster, not 386.
- Refund failures → 1 refund cluster.
- Noise reduction >90%.

## Evidence

- Policy Drift must show Claim v3, Reality v4, Diff v3 → v4.
- Refund Missing must show Expected Refund, Actual None.
- Wrong File must show Expected auth.py, Actual README.md.

## Root cause

- Policy Drift → policy loader references v3.
- Missing Refund → confirmation before persistence.
- Wrong File → incorrect target selection.

## Recommendation

- Location suggested: `policy_loader.py` for policy drift.
- Prompt contains Problem, Cause, Goal, Constraints.
- Patch preview looks realistic.

## Reverification

- Policy Drift: 386 → 16, 95.8%.
- Refund Missing: 87 → 2, 97.7%.
- Email Mismatch: 52 → 5, 90.4%.

## Demo

- Offline run → demo still works.
- Cold start → demo works immediately.
- Repeated runs → identical output.
- Human testers understand the value proposition.
