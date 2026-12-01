# Severity Engine Specification (Stage 4.2)

Converts a classified failure into a business priority.

## Formula

Severity Score = Impact x Radius x Frequency

## Bands

- Critical: 500+
- High: 200-499
- Medium: 50-199
- Low: 0-49

## Priority labels

- Critical -> Fix Immediately
- High -> Fix This Sprint
- Medium -> Monitor
- Low -> Informational

## Impact

Damage caused. Mapped by failure type and source (customer harm 10, financial loss 9,
trust damage 8, compliance 8, engineering 5, cosmetic 2).

## Radius

Blast radius from affected entity count: 1 / 3 / 5 / 8 / 10.

## Frequency

Occurrence count: 1 / 3 / 5 / 8 / 10.

## Narrative

Human-readable story including affected count and priority.

Code: `backend/severity_engine/`.
API: `POST /api/v1/failures/prioritize`.
Tests: `tests/unit/test_severity_engine.py`.
