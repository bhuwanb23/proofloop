"""SQLite connection management and schema initialization."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from backend.config import settings

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS verification_run (
  run_id       TEXT PRIMARY KEY,
  name         TEXT NOT NULL,
  timestamp    TEXT NOT NULL,
  status       TEXT NOT NULL,
  source       TEXT NOT NULL,
  trace_ref    TEXT NOT NULL,
  metrics      TEXT
);

CREATE TABLE IF NOT EXISTS claim (
  claim_id          TEXT PRIMARY KEY,
  run_id            TEXT NOT NULL REFERENCES verification_run(run_id) ON DELETE CASCADE,
  claim_type        TEXT NOT NULL,
  text              TEXT NOT NULL,
  normalized_action TEXT NOT NULL,
  source_span       TEXT NOT NULL,
  confidence        REAL NOT NULL DEFAULT 0,
  payload           TEXT,
  status            TEXT NOT NULL DEFAULT 'extracted'
);

CREATE TABLE IF NOT EXISTS artifact (
  artifact_id     TEXT PRIMARY KEY,
  artifact_type   TEXT NOT NULL,
  artifact_source TEXT NOT NULL,
  artifact_data   TEXT NOT NULL,
  normalized      TEXT,
  version         TEXT,
  timestamp       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS verification_result (
  result_id   TEXT PRIMARY KEY,
  run_id      TEXT NOT NULL REFERENCES verification_run(run_id) ON DELETE CASCADE,
  claim_id    TEXT NOT NULL REFERENCES claim(claim_id) ON DELETE CASCADE,
  artifact_id TEXT REFERENCES artifact(artifact_id) ON DELETE SET NULL,
  status      TEXT NOT NULL,
  gap_type    TEXT NOT NULL,
  score       REAL NOT NULL DEFAULT 0,
  reason      TEXT NOT NULL,
  evidence    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS failure_mode (
  failure_id         TEXT PRIMARY KEY,
  run_id             TEXT NOT NULL REFERENCES verification_run(run_id) ON DELETE CASCADE,
  category           TEXT NOT NULL,
  name               TEXT NOT NULL,
  severity           TEXT NOT NULL,
  severity_score     INTEGER NOT NULL,
  occurrences        INTEGER NOT NULL,
  impact_score       INTEGER NOT NULL,
  frequency          INTEGER NOT NULL,
  blast_radius       INTEGER NOT NULL,
  root_cause         TEXT,
  affected_claim_ids TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS fix_suggestion (
  fix_id      TEXT PRIMARY KEY,
  failure_id  TEXT NOT NULL REFERENCES failure_mode(failure_id) ON DELETE CASCADE,
  explanation TEXT NOT NULL,
  file        TEXT,
  line        INTEGER,
  prompt      TEXT,
  patch       TEXT,
  confidence  REAL NOT NULL DEFAULT 0,
  applied     INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_claim_run ON claim(run_id);
CREATE INDEX IF NOT EXISTS idx_result_run ON verification_result(run_id);
CREATE INDEX IF NOT EXISTS idx_failure_run ON failure_mode(run_id);
CREATE INDEX IF NOT EXISTS idx_fix_failure ON fix_suggestion(failure_id);

CREATE TABLE IF NOT EXISTS idempotency_record (
  operation    TEXT NOT NULL,
  key          TEXT NOT NULL,
  request_hash TEXT NOT NULL,
  status_code  INTEGER NOT NULL,
  response     TEXT NOT NULL,
  created_at   TEXT NOT NULL,
  PRIMARY KEY (operation, key)
);
"""


def get_connection() -> sqlite3.Connection:
    """Open a SQLite connection with foreign keys enabled."""
    path = Path(settings.sqlite_path)
    if path.parent and str(path.parent) not in ("", "."):
        path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """Create tables if they do not exist."""
    with get_connection() as conn:
        conn.executescript(SCHEMA)


def check_db() -> bool:
    """Return True if the database is reachable."""
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
        return True
    except sqlite3.Error:
        return False
