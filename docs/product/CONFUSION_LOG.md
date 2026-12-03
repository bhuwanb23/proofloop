# Confusion Log (Stage 8.3)

Observed misunderstandings during the 30-second comprehension test. One entry per
confusion event. Used to drive the Demo Refinement Loop.

## Common Failure Modes (pre-cataloged)

### CF-1 — Too much architecture

- Symptom: participant asks about connectors, engines, pipelines, or how it
  works internally.
- Root cause: messaging leads with technology instead of the customer complaint.
- Fix: Remove architecture from the demo. Show only the customer complaint and
  the number. See MESSAGING_FIXES.md.

### CF-2 — People think it's tracing

- Symptom: "So it's like LangSmith / tracing / observability."
- Root cause: differentiation line not landed.
- Fix: Repeat "Verifies reality." Differentiate from observability. See
  OBJECTION_HANDLING.md Q1-Q2.

### CF-3 — People don't understand value

- Symptom: "I'm not sure what problem this solves."
- Root cause: demo starts on the dashboard instead of the customer complaint.
- Fix: Start with the customer complaint email, not the dashboard.

## Observed Confusion Entries

| ID | Date | Tester | Group | Confusion point | Severity | Fix applied | Resolved? |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

Severity: High (blocks understanding) / Medium (partial) / Low (cosmetic).

## Confusion Point Tally (running)

| Confusion point | Count | Group skew | Status |
|---|---:|---|---|
| "Looks like LangSmith / tracing" | 0 | | Open |
| "Not sure what problem this solves" | 0 | | Open |
| "Too much architecture" | 0 | | Open |
| "Don't understand 386" | 0 | | Open |
| "Don't understand Policy Drift" | 0 | | Open |
| "Don't see the improvement" | 0 | | Open |
| "Forgot product name" | 0 | | Open |
| "Forgot one-line" | 0 | | Open |

## Rules

- Log every confusion, even minor ones. Do not filter.
- Record verbatim quotes, not paraphrases.
- A confusion is "resolved" only after a retest shows it no longer occurs.
- If a confusion recurs after a fix, escalate: the fix did not work.