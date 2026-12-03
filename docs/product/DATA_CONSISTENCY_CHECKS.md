# Data Consistency Checks (Stage 8.2)

## Cross-layer number match (Policy Drift)

| Layer | Affected count |
|---|---|
| Dashboard | 386 |
| Failure Explorer | 386 |
| Evidence Viewer | 386 |
| Fix Panel | 386 |
| Before/After | 386 → 16 |

All must match. Verified by `demo_check.py --live`.

## Database validation

- Runs created correctly.
- Claims stored correctly.
- Failures stored correctly.
- Recommendations stored correctly.
- Reverification stored correctly.
- No orphan records.

Verified by the SQLite repositories and the integration tests in
`tests/integration/`.

## State management

- Open Policy Drift, switch to Refund Missing, switch back → correct state, no
  stale data. Verified by `demo_check.py --live` scenario switching.
