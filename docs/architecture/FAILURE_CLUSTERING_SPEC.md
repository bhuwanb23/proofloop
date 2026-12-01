# Failure Clustering Specification (Stage 4.3)

Groups classified failures into failure modes (clusters).

## Clustering key

`grouping_key` (or `failure_type:source:reason_code` fallback).

## Pattern naming

Human-friendly names (e.g. Policy Drift, Missing Refund Artifacts).

## Root cause aggregation

One root cause per cluster.

## Statistics

failure_count, affected_entities, severity, examples.

## API

`POST /api/v1/failures/cluster`.

Code: `backend/clustering/`.
Tests: `tests/unit/test_clustering.py`, `tests/scenarios/test_clustering_golden.py`.
