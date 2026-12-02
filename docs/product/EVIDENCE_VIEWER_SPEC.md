# Evidence Viewer Specification (Stage 6.3)

The trust screen. It proves a finding with claim, artifact, diff, supporting evidence, and explained confidence.

## Route

`/evidence/[cluster_id]`.

## Sections

1. Evidence header — cluster, failure ID, severity, confidence, affected count.
2. Original claim — verbatim claim and metadata.
3. Reality artifact — system-of-record artifact and key facts.
4. Difference analysis — expected vs actual.
5. Supporting evidence — connector and verification evidence.
6. Confidence & validation — explained score.

## Levels

Executive, Engineer, Raw JSON tabs.

## Non-goals

No trace viewer, log viewer, span explorer, token analytics, or JSON dump as the primary view.
