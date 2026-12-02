# Failure Explorer Specification (Stage 6.2)

Investigation workspace opened from a dashboard cluster.

## Sections

1. Failure header — name, severity, affected entities, confidence, status, first/last seen.
2. Impact summary — customer, financial, trust, engineering outcomes.
3. Root cause snapshot — description, confidence, investigation trail.
4. Evidence — claim, artifact, diff.
5. Representative examples — up to five.
6. Timeline & spread — simple four-bucket chart.
7. Recommended fix — title, location, confidence, patch, verification steps.

## Route

`/failures/[cluster_id]`.

## API

`POST /api/v1/failures/explorer` with `trace`, `affected_count`, and `cluster_id`.

## Non-goals

No raw log viewer, trace tree, span waterfall, token analytics, or monitoring console.
