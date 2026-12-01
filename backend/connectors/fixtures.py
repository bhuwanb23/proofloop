"""Fixture loading — the offline reality source used by the MVP connectors."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULT_FIXTURES_ROOT = Path(__file__).resolve().parents[2] / "demo"


def resolve_root(root: str | Path | None) -> Path:
    return Path(root) if root is not None else DEFAULT_FIXTURES_ROOT


def read_json(root: str | Path | None, relative_path: str) -> Any | None:
    """Read a JSON fixture, returning None if it is missing or invalid."""
    path = resolve_root(root) / relative_path
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def read_text(root: str | Path | None, relative_path: str) -> str | None:
    """Read a text fixture, returning None if it is missing."""
    path = resolve_root(root) / relative_path
    if not path.exists():
        return None
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return None


def parse_front_matter(text: str) -> dict[str, str]:
    """Parse a minimal YAML-like front matter block (key: value)."""
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    data: dict[str, str] = {}
    for line in parts[1].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip()
    return data
