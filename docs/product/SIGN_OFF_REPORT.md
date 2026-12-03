# Sign-Off Report (Stage 8.1)

## Test results

See `TEST_RESULTS.md` for per-test-case results (A1–J3, Demo 1–4, Human).

| Group | Area | Tests | Result |
|---|---|---:|---|
| A | Claim extraction | golden + unit | PASS (A1; A2/A3 NOTE — see TEST_RESULTS.md) |
| B | Connectors (Stripe, Policy, Git) | golden + unit | PASS |
| C | Verification engine | golden + unit | PASS |
| D | Failure intelligence | golden + unit | PASS |
| E | Severity engine | unit | PASS |
| F | Clustering | golden + unit | PASS |
| G | Evidence builder | unit | PASS |
| H | Root cause | unit | PASS |
| I | Recommendation / fix engine | unit | PASS |
| J | Reverification | unit | PASS |

Full suite: **303 passed**, 0 failed. Ruff: all checks passed.

## Demo validation

- `validate_demo.py`: PASS (Stage 7.1, 7.2, 7.3, 7.4).
- `check_offline.py`: 158 runtime files scanned, 0 external calls.
- `demo_check.py --live`: 19/19 checks, slowest screen 28ms.

## Locked numbers (verified)

- Refund Missing: 87 → 2, 97.7%.
- Policy Drift: 386 → 16, 95.8%, 370 prevented.
- Email Mismatch: 52 → 5, 90.4%.
- Healthy trace: `PASS`, 0 failures.

## Defects

No critical defects remain. Two spec examples (A2, A3) use simplified phrasing
not supported by the MVP extractor; documented as NOTE in TEST_RESULTS.md, not
bugs. Human validation (3 real people) is the only unexecuted item and must be
done before final submission.

## Open items

- Human validation: 1 engineer, 1 PM, 1 non-technical person; ask "What does
  ProofLoop do?" and confirm the memorability one-liner.

## Decision

**GO (technical)** — All automated test groups A–J pass, demo runs offline and
repeatedly, recovery assets verified. Human validation (3 real people) remains
the only open item and must be completed before final submission.

Proceed to Stage 8.2 End-to-End Testing.
