# Fix Panel Specification (Stage 6.4)

Action center that turns a root cause into a clear remediation plan.

## Route

`/fixes/[cluster_id]`.

## Sections

1. Problem summary.
2. Recommended fix hero (action, why, expected result).
3. Root cause and investigation summary.
4. Suggested locations (max three, with confidence and reason).
5. AI execution prompt with copy button.
6. Patch preview labeled not verified.
7. Verification plan.
8. Risk estimate.
9. Alternative fixes above 70% confidence.

## Non-goals

No AI chat window, IDE, GitHub clone, auto-fix service, agent runtime, or PR generator. ProofLoop recommends; the user applies.
