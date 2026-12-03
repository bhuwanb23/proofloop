# Internal Test Plan (Stage 8.1)

Stage 8.1 stops building and starts attacking. The question is no longer "does
ProofLoop work?" but "can we break it before judges do?"

## Philosophy

ProofLoop has a dangerous obligation: it says reality disagrees with AI. If
ProofLoop is wrong, trust collapses immediately. Internal testing is therefore
stricter than typical hackathon testing.

## Testing pyramid

1. Component testing — each subsystem alone.
2. Pipeline testing — systems together.
3. Scenario testing — real demo stories.
4. Judge testing — humans understand the outputs.

## Test groups

| Group | Area | Key metric |
|---|---|---|
| A | Claim extraction | >95% accuracy on demo datasets |
| B | Connectors (Stripe, Policy, Git) | 100% deterministic, 0 random outcomes |
| C | Verification engine (PASS/FAIL/PARTIAL/STALE) | 100% rule consistency |
| D | Failure intelligence classification | No uncategorized failures |
| E | Severity engine | Policy Drift always ranks above Wrong File |
| F | Clustering | >90% noise reduction; 386 failures → 1 cluster |
| G | Evidence | Any engineer understands a finding in <10s |
| H | Root cause | Believable and evidence-backed |
| I | Recommendation | Actionable, with location and patch |
| J | Reverification | Exact improvement percentages |

## Validation philosophy for each claim

Every ProofLoop output must be reproducible. The same trace + artifacts must
produce the same verdict, cluster, root cause, fix, and improvement percentage
on every run. No randomness, no API dependency, no network.

## Demo validation

The demo must run offline, repeatedly, from a cold start, and every screen must
load in under 1 second. See `DEMO_VALIDATION_CHECKLIST.md`.

## Human validation

Show the demo to one engineer, one PM, and one non-technical person. Ask: "What
does ProofLoop do?" Expected answer: "It finds AI failures before customers do,
shows why they happened, and proves the fix worked." If not, the UI or
narrative needs work.

## Sign-off

See `SIGN_OFF_REPORT.md` for the go/no-go decision.
