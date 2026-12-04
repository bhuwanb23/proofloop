"""Helpers for the API's optional idempotency-key contract."""

from __future__ import annotations

import hashlib
import inspect
import json
from functools import wraps
from threading import Lock
from typing import Any

from fastapi.responses import JSONResponse

from backend.api.responses import error_response
from backend.storage.repositories import IdempotencyRepository

_LOCKS: dict[str, Lock] = {}
_LOCKS_GUARD = Lock()


def synchronized(operation: str):
    """Serialize one idempotent operation within a worker process."""
    with _LOCKS_GUARD:
        lock = _LOCKS.setdefault(operation, Lock())

    def decorator(function):
        @wraps(function)
        def wrapped(*args, **kwargs):
            with lock:
                return function(*args, **kwargs)

        wrapped.__signature__ = inspect.signature(function, eval_str=True)
        return wrapped

    return decorator


def request_hash(payload: Any) -> str:
    """Create a stable hash for a JSON-compatible request payload."""
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def replay(
    repository: IdempotencyRepository,
    operation: str,
    key: str | None,
    payload: Any,
) -> tuple[str, str] | JSONResponse | None:
    """Return a replay response, a conflict, or the hash to save later."""
    if not key:
        return None
    current_hash = request_hash(payload)
    existing = repository.get(operation, key)
    if existing is None:
        return (key, current_hash)
    if existing["request_hash"] != current_hash:
        return error_response(
            409,
            "IDEMPOTENCY_CONFLICT",
            "The idempotency key was already used with a different request.",
        )
    return JSONResponse(
        status_code=existing["status_code"],
        content=existing["response"],
    )
