# ADR-002 — FastAPI for the backend

**Status:** Accepted
**Date:** 2026-12-01

## Context

The backend needs typed request/response contracts, fast iteration, and easy LLM
integration.

## Decision

Use Python 3.11+ with FastAPI and Pydantic v2.

## Consequences

- Automatic OpenAPI docs at `/docs`.
- Strong typing via Pydantic models shared with the domain layer.
- Async support if a connector needs it; the MVP can stay synchronous.
- The frontend consumes the same wire shapes defined in `shared/`.
