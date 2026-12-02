# Dashboard Specification (Stage 6.1)

Executive command center answering "Should I be worried right now?"

## Sections

1. Hero summary — top failure mode, affected customers, severity, confidence.
2. Executive metrics — affected customers, critical clusters, coverage, confidence.
3. Top failure clusters — ranked list with severity badges.
4. Root cause spotlight.
5. Recommended action with location, prompt copy, patch preview, verification steps.
6. Reverification impact — before → after and improvement %.

## Routes

- `/` — executive dashboard.

## Data

Cluster, root cause, fix recommendation, and reverification endpoints at `/api/v1`.
Demo traces: `frontend/public/demo/traces/policy_drift.json` and `policy_drift_after.json`.

## Non-goals

No log explorer, trace tree, span viewer, metrics dashboard, or Grafana clone.
