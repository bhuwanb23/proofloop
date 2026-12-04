"""SQLite repositories for persisted verification runs."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any

from backend.models.entities import VerificationRun
from backend.storage.db import get_connection


class RunRepository:
    """Persistence for verification runs and their source traces."""

    def create(self, run: VerificationRun, trace: dict[str, Any]) -> VerificationRun:
        """Store a run and its trace atomically."""
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO verification_run
                    (run_id, name, timestamp, status, source, trace_ref, metrics)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run.run_id,
                    run.name,
                    run.timestamp.isoformat(),
                    run.status,
                    run.source,
                    json.dumps(trace, separators=(",", ":")),
                    json.dumps(run.metrics, separators=(",", ":")),
                ),
            )
        return run

    def get(self, run_id: str) -> VerificationRun | None:
        """Return a run by id, or ``None`` when it does not exist."""
        with get_connection() as conn:
            row = conn.execute(
                """
                SELECT run_id, name, timestamp, status, source, trace_ref, metrics
                FROM verification_run
                WHERE run_id = ?
                """,
                (run_id,),
            ).fetchone()
        return self._to_entity(row) if row else None

    def get_trace(self, run_id: str) -> dict[str, Any] | None:
        """Return the stored source trace for a run."""
        with get_connection() as conn:
            row = conn.execute(
                "SELECT trace_ref FROM verification_run WHERE run_id = ?",
                (run_id,),
            ).fetchone()
        if not row:
            return None
        try:
            trace = json.loads(row["trace_ref"])
        except (TypeError, json.JSONDecodeError):
            return None
        return trace if isinstance(trace, dict) else None

    def list(
        self,
        *,
        limit: int = 50,
        status: str | None = None,
        before: tuple[str, str] | None = None,
    ) -> list[VerificationRun]:
        """Return the newest runs, optionally filtered by status and cursor."""
        query = """
            SELECT run_id, name, timestamp, status, source, trace_ref, metrics
            FROM verification_run
        """
        conditions: list[str] = []
        params: list[Any] = []
        if status:
            conditions.append("status = ?")
            params.append(status)
        if before:
            conditions.append("(timestamp < ? OR (timestamp = ? AND run_id < ?))")
            params.extend((before[0], before[0], before[1]))
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY timestamp DESC, run_id DESC LIMIT ?"
        params.append(limit)
        with get_connection() as conn:
            rows = conn.execute(query, tuple(params)).fetchall()
        return [self._to_entity(row) for row in rows]

    def update(self, run_id: str, *, status: str, metrics: dict[str, Any]) -> bool:
        """Update run progress and metrics; return whether the run exists."""
        with get_connection() as conn:
            cursor = conn.execute(
                """
                UPDATE verification_run
                SET status = ?, metrics = ?
                WHERE run_id = ?
                """,
                (
                    status,
                    json.dumps(metrics, separators=(",", ":")),
                    run_id,
                ),
            )
        return cursor.rowcount == 1

    @staticmethod
    def _to_entity(row: Any) -> VerificationRun:
        metrics: dict[str, Any] = {}
        try:
            decoded_metrics = json.loads(row["metrics"] or "{}")
            if isinstance(decoded_metrics, dict):
                metrics = decoded_metrics
        except (TypeError, json.JSONDecodeError):
            pass
        return VerificationRun(
            run_id=row["run_id"],
            name=row["name"],
            timestamp=datetime.fromisoformat(row["timestamp"]),
            status=row["status"],
            source=row["source"],
            trace_ref=row["trace_ref"],
            metrics=metrics,
        )


class IdempotencyRepository:
    """Persistence for idempotency keys scoped to an API operation."""

    def get(self, operation: str, key: str) -> dict[str, Any] | None:
        with get_connection() as conn:
            row = conn.execute(
                """
                SELECT request_hash, status_code, response
                FROM idempotency_record
                WHERE operation = ? AND key = ?
                """,
                (operation, key),
            ).fetchone()
        if row is None:
            return None
        try:
            response = json.loads(row["response"])
        except (TypeError, json.JSONDecodeError):
            return None
        return {
            "request_hash": row["request_hash"],
            "status_code": row["status_code"],
            "response": response,
        }

    def save(
        self,
        operation: str,
        key: str,
        request_hash: str,
        status_code: int,
        response: dict[str, Any],
    ) -> None:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO idempotency_record
                    (operation, key, request_hash, status_code, response, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    operation,
                    key,
                    request_hash,
                    status_code,
                    json.dumps(response, separators=(",", ":")),
                    datetime.now(UTC).isoformat(),
                ),
            )


class ClaimRepository:
    """Persistence for Claim."""


class ArtifactRepository:
    """Persistence for Artifact."""


class VerificationRepository:
    """Persistence for VerificationResult."""


class FailureRepository:
    """Persistence for FailureMode."""


class FixRepository:
    """Persistence for FixSuggestion."""
