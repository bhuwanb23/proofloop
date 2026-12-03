# Judge Test Plan (Stage 8.3)

Stage 8.1 asked: does it work? Stage 8.2 asked: does the whole system work?
Stage 8.3 asks the only question that matters for a hackathon judge:

> "Can a complete stranger understand ProofLoop in 30 seconds?"

This stage does **not** test correctness, architecture, or performance. It tests
**understanding**. Many hackathon teams fail this test: they build impressive
technology that requires five minutes of explanation. Judges typically decide
within 30-60 seconds whether they understand the project.

## Stage Mission

Validate **clarity**, not technology. The objective:

```
A stranger sees ProofLoop
        ↓
  30 seconds later
        ↓
Accurately explains what it does
```

If a stranger cannot explain your product, judges will not either.

## Success Definition

At the end of a 30-second exposure, the person should say something close to:

> This finds AI failures before customers do, shows why they happened, and
> proves the fix worked.

Anything significantly worse means a **messaging problem**, not an engineering
problem.

## Test Participants

Use three groups.

### Group A — Engineers

Examples: developers, SDEs, hackathon participants, open-source contributors.

- Question: Do they understand the architecture value?
- Expected reaction: "Oh. This verifies reality."
- Bad reaction: "Looks like LangSmith." (immediate red flag)

### Group B — Product People

Examples: PMs, founders, startup builders.

- Question: Do they understand the pain?
- Expected reaction: "Customers find issues first today. This solves that."
- Bad reaction: "I'm not sure what problem this solves."

### Group C — Non-Technical Users

Examples: friends, students, family members, designers.

- Question: Do they understand the idea?
- Expected reaction: "AI says one thing, reality says another, your product
  checks reality."
- Bad reaction: "I don't get it."

### Minimum sample

At least 10 people total, with at least one participant in each of Group A,
Group B, and Group C. Engineers, PMs/founders, and non-technical users must all
be represented (exit criterion).

## Testing Protocol

Every participant gets **30 seconds only**. No explanation, no help, no pitching.
Do not narrate the UI. Let the screens speak.

### Step 1 — Dashboard (10 seconds)

Show exactly:

```
🚨 Policy Drift
386 Customers Affected
Critical
```

Time: 10 seconds.

### Step 2 — Evidence View (10 seconds)

Show exactly:

```
Claim:   Policy v3
Reality: Policy v4
Diff:    v3 → v4
```

Time: 10 seconds.

### Step 3 — Before / After (10 seconds)

Show exactly:

```
386
 ↓
16

95.8% Improvement
```

Time: 10 seconds.

Total: 30 seconds.

## The Five Questions

Ask immediately after the 30-second exposure. No prompting.

### Q1 — What does this product do?

- Ideal: Checks whether AI claims are actually true.
- Acceptable: Finds AI mistakes.
- Bad: Monitoring platform.

### Q2 — What problem is being solved?

- Ideal: Customers discovering failures first.
- Bad: Not sure.

### Q3 — What is Policy Drift?

- Ideal: AI used old information.
- Bad: Some technical issue.

### Q4 — Why is 386 important?

- Ideal: Number of affected customers.
- Bad: No idea.

### Q5 — What happened after the fix?

- Ideal: Failures dropped dramatically.
- Bad: Not sure.

## Scoring Rubric

Score every participant on five dimensions, 0-10 each (max 50).

| Dimension | Definition |
|---|---|
| Understanding | Did they understand the product? |
| Problem Clarity | Did they understand the pain? |
| Differentiation | Did they understand why it's different? |
| Outcome Clarity | Did they understand the improvement? |
| Memorability | Can they repeat the idea? |

### Target scores

| Band | Score |
|---|---|
| Excellent | 45+ |
| Good | 40+ |
| Risky | 35-39 |
| Rework Needed | Below 35 |

## The LangSmith Test

Must be run. Ask:

> "What makes this different from observability?"

- Ideal answer: "Observability records what happened. ProofLoop verifies
  reality."
- If people answer "Looks like monitoring," messaging must be fixed.

## Memory Test

After 10 minutes, ask:

- What was the product called?
- What did it do?

- Ideal: ProofLoop / finds AI failures before customers do.
- Bonus if they remember "Policy Drift."

## Confusion Detection

Track confusion points. Common failure modes and fixes:

### Common Failure 1 — Too much architecture

- Symptom: participant asks about connectors, engines, pipelines.
- Fix: Remove architecture from the demo. Show only the customer complaint and
  the number.

### Common Failure 2 — People think it's tracing

- Symptom: "So it's like LangSmith / tracing."
- Fix: Repeat "Verifies reality." Differentiate from observability.

### Common Failure 3 — People don't understand value

- Symptom: "I'm not sure what problem this solves."
- Fix: Start with the customer complaint email, not the dashboard.

## Signal Collection Sheet

For every tester, record:

| Field | Value |
|---|---|
| Tester ID | |
| Group (A/B/C) | |
| Product Understood? | Yes/No |
| Problem Understood? | Yes/No |
| Difference Understood? | Yes/No |
| Improvement Understood? | Yes/No |
| Would Use? | Yes/No |
| Q1-Q5 answers | verbatim |
| LangSmith Test answer | verbatim |
| Memory Test (10 min) | product name + one-line |
| Score (0-50) | |
| Confusion points | free text |

## Success Criteria

The stage passes if:

- 80%+ of testers can explain the product
- 80%+ understand the customer problem
- 80%+ understand the before/after value
- 80%+ understand Policy Drift
- 80%+ can differentiate from observability

## Demo Refinement Loop

```
Test
  ↓
Observe Confusion
  ↓
Adjust Messaging
  ↓
Retest
```

Repeat until results stabilize. Every change is logged in
[MESSAGING_FIXES.md](./MESSAGING_FIXES.md).

## Deliverables

- `JUDGE_TEST_PLAN.md` — this file, complete methodology.
- `COMPREHENSION_SCORECARD.md` — scoring template.
- `CONFUSION_LOG.md` — observed misunderstandings.
- `MESSAGING_FIXES.md` — changes made.
- `TEST_REPORT.md` — results summary.

## Exit Criteria

Stage 8.3 passes when:

- ✅ At least 10 people tested
- ✅ Engineers tested
- ✅ PMs/Founders tested
- ✅ Non-technical users tested
- ✅ 80%+ can explain product
- ✅ 80%+ understand value proposition
- ✅ 80%+ understand before/after improvement
- ✅ 80%+ differentiate from observability
- ✅ Confusion points cataloged
- ✅ Messaging refined
- ✅ Product narrative stabilized

## Stage 8.3 Outcome

At completion, you should have evidence that:

- The product works ✅ (Stage 8.1)
- The workflow works ✅ (Stage 8.2)
- The demo works ✅ (Stage 7.3)
- And most importantly: **people understand it** ✅

This is the final validation of the story itself before moving to Stage 8.4
Scope Cleanup & Hardening.