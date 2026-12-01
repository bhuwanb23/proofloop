"""Policy parsing and normalization.

Converts Markdown, JSON and YAML policy documents into one normalized
``PolicyArtifact``. Parsing is deliberately conservative: a document that has no
version, no rules and no explicit policy metadata is not a policy.

Supported formats
-----------------
* Markdown — YAML front matter plus prose rules ("within **30 days**")
* JSON     — ``policy_id`` / ``version`` / ``status`` / ``rules`` / ``decisions``
* YAML     — a small safe subset (top-level scalars, a ``rules`` map and a
  ``decisions`` list); no anchors, tags or multi-document streams
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from backend.connectors.fixtures import parse_front_matter
from backend.connectors.policy_artifacts import (
    PolicyArtifact,
    PolicyDecision,
    PolicyRule,
    normalize_rule_key,
    normalize_rule_value,
)

SUPPORTED_FORMATS = {"markdown", "json", "yaml"}

FORMAT_BY_SUFFIX = {
    ".md": "markdown",
    ".markdown": "markdown",
    ".json": "json",
    ".yaml": "yaml",
    ".yml": "yaml",
}

METADATA_KEYS = {
    "author",
    "description",
    "effective",
    "effective_date",
    "name",
    "policy",
    "policy_id",
    "status",
    "superseded",
    "superseded_date",
    "title",
    "version",
}

_VERSION_RE = re.compile(r"\bv(\d+)\b", re.IGNORECASE)
_WITHIN_RE = re.compile(r"\bwithin\s+\*{0,2}(\d+)\s*\*{0,2}\s*days?\b", re.IGNORECASE)
_BULLET_RULE_RE = re.compile(r"^\s*[-*]\s*([A-Za-z][\w -]*?)\s*:\s*(.+?)\s*$")
_HEADING_RE = re.compile(r"^#\s+(.+)$", re.MULTILINE)


def detect_format(ref: str, text: str = "") -> str:
    """Detect a policy format from the file path, then from the content."""
    by_suffix = FORMAT_BY_SUFFIX.get(Path(ref).suffix.lower())
    if by_suffix is not None:
        return by_suffix

    stripped = text.lstrip()
    if stripped.startswith(("{", "[")):
        return "json"
    if stripped.startswith("---"):
        return "markdown"

    first_line = stripped.splitlines()[0] if stripped else ""
    if not stripped.startswith("#") and re.match(r"^[A-Za-z_][\w-]*\s*:", first_line):
        return "yaml"
    return "markdown"


def parse_policy(text: str, ref: str = "", fmt: str | None = None) -> PolicyArtifact | None:
    """Parse one policy document into a normalized artifact.

    Returns ``None`` when the document is empty, malformed, or not recognizably
    a policy (no version, rules or explicit metadata).
    """
    if not text or not text.strip():
        return None

    resolved_format = (fmt or detect_format(ref, text)).lower()
    if resolved_format not in SUPPORTED_FORMATS:
        return None

    try:
        if resolved_format == "json":
            data = json.loads(text)
        elif resolved_format == "yaml":
            data = _parse_yaml(text)
        else:
            data = _parse_markdown(text)
    except (json.JSONDecodeError, TypeError, ValueError):
        return None

    if not isinstance(data, dict):
        return None

    try:
        return _build_artifact(data, ref=ref, fmt=resolved_format)
    except (TypeError, ValueError):
        return None


def _parse_markdown(text: str) -> dict[str, Any]:
    front = parse_front_matter(text)
    data: dict[str, Any] = {key: _coerce(value) for key, value in front.items()}

    heading = _HEADING_RE.search(text)
    if heading:
        data.setdefault("title", heading.group(1).strip())

    rules: dict[str, Any] = {}
    for key, value in front.items():
        if key.lower() in METADATA_KEYS:
            continue
        rules[key] = _coerce(value)

    for line in text.splitlines():
        bullet = _BULLET_RULE_RE.match(line)
        if bullet and bullet.group(1).strip().lower() not in METADATA_KEYS:
            rules[bullet.group(1).strip()] = bullet.group(2).strip()

    known = {normalize_rule_key(key) for key in rules}
    if "refund_window" not in known:
        within = _WITHIN_RE.search(text)
        if within:
            rules["refund_window"] = f"{within.group(1)} days"

    if rules:
        data["rules"] = rules
    return data


def _parse_yaml(text: str) -> dict[str, Any]:
    """Parse the safe YAML subset used by policy documents.

    Supports top-level ``key: value`` scalars, one indented ``rules:`` map and a
    ``decisions:`` list of ``- outcome: condition`` items.
    """
    data: dict[str, Any] = {}
    current_key: str | None = None

    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        indent = len(raw_line) - len(raw_line.lstrip())
        if stripped.startswith("- "):
            if current_key is not None and isinstance(data.get(current_key), list):
                data[current_key].append(_coerce(stripped[2:].strip()))
            continue

        if ":" not in stripped:
            continue

        key, value = stripped.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            continue

        if indent == 0:
            current_key = key
            data[key] = [] if value == "" else _coerce(value)
            continue

        if current_key is None:
            continue

        container = data.get(current_key)
        if isinstance(container, list):
            if container:
                continue
            data[current_key] = {}
            container = data[current_key]
        if isinstance(container, dict):
            container[key] = _coerce(value)

    return data


def _build_artifact(data: dict[str, Any], *, ref: str, fmt: str) -> PolicyArtifact | None:
    title = _text(data.get("title")) or ""
    policy_id = _text(data.get("policy_id")) or _text(data.get("policy"))
    if not policy_id:
        policy_id = _derive_policy_id(title, ref)

    version = normalize_version(
        data.get("version") or _version_from_text(title) or _version_from_text(Path(ref).stem)
    )
    effective_date = _text(data.get("effective_date")) or _text(data.get("effective"))
    superseded_date = _text(data.get("superseded_date")) or _text(data.get("superseded"))
    author = _text(data.get("author"))

    status = (_text(data.get("status")) or "").lower()
    if not status:
        if superseded_date:
            status = "superseded"
        elif version != "unknown":
            status = "active"
        else:
            status = "unknown"

    rules = _build_rules(data.get("rules"))
    decisions = _build_decisions(data.get("decisions"), rules)

    explicit = any(
        key in data for key in ("version", "policy_id", "status", "rules", "decisions")
    )
    if version == "unknown" and not rules and not explicit:
        return None

    return PolicyArtifact.build(
        policy_id=policy_id,
        version=version,
        status=status,
        effective_date=effective_date,
        superseded_date=superseded_date,
        author=author,
        fmt=fmt,
        source_ref=ref,
        rules=rules,
        decisions=decisions,
        metadata={"title": title} if title else {},
    )


def _build_rules(raw: Any) -> list[PolicyRule]:
    if isinstance(raw, dict):
        items: list[tuple[Any, Any]] = list(raw.items())
    elif isinstance(raw, list):
        items = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            key = item.get("rule") or item.get("key") or item.get("name")
            if not key:
                continue
            items.append(
                (
                    key,
                    {
                        "value": item.get("value"),
                        "unit": item.get("unit"),
                        "description": item.get("description", ""),
                        "required": item.get("required", True),
                    },
                )
            )
    else:
        return []

    rules: list[PolicyRule] = []
    seen: set[str] = set()
    for key, value in items:
        rule_key = normalize_rule_key(str(key))
        if not rule_key or rule_key in seen:
            continue

        unit: str | None = "days" if re.search(r"_days?$", str(key), re.IGNORECASE) else None
        description = ""
        required = True
        if isinstance(value, dict):
            unit = _text(value.get("unit")) or unit
            description = str(value.get("description") or "")
            required = bool(value.get("required", True))
            value = value.get("value")

        normalized, inferred_unit = normalize_rule_value(value, unit)
        rules.append(
            PolicyRule(
                rule=rule_key,
                value=normalized,
                unit=inferred_unit,
                description=description,
                required=required,
            )
        )
        seen.add(rule_key)
    return rules


def _build_decisions(raw: Any, rules: list[PolicyRule]) -> list[PolicyDecision]:
    decisions: list[PolicyDecision] = []
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, dict):
                outcome = str(item.get("outcome") or item.get("decision") or "").lower()
                if not outcome:
                    continue
                decisions.append(
                    PolicyDecision(
                        outcome=outcome,
                        condition=str(item.get("condition") or ""),
                        description=str(item.get("description") or ""),
                    )
                )
            elif isinstance(item, str) and item.strip():
                outcome, _, condition = item.partition(":")
                decisions.append(
                    PolicyDecision(outcome=outcome.strip().lower(), condition=condition.strip())
                )
    if decisions:
        return decisions

    window = next((rule for rule in rules if rule.rule == "refund_window"), None)
    if window is None or window.value is None:
        return []
    return [
        PolicyDecision(
            outcome="allowed",
            condition=f"customer_days <= {window.value}",
            description=f"Refund allowed within {window.value} days",
        ),
        PolicyDecision(
            outcome="denied",
            condition=f"customer_days > {window.value}",
            description=f"Refund denied after {window.value} days",
        ),
    ]


def _derive_policy_id(title: str, ref: str) -> str:
    base = title or Path(ref).stem
    base = _VERSION_RE.sub("", base)
    slug = re.sub(r"[^a-z0-9]+", "_", base.lower()).strip("_")
    return slug or "policy"


def normalize_version(value: Any) -> str:
    if value is None:
        return "unknown"
    text = str(value).strip().lower()
    if not text or text in {"null", "none", "unknown"}:
        return "unknown"
    match = re.search(r"v?(\d+)", text)
    return f"v{match.group(1)}" if match else text


def _version_from_text(value: str) -> str | None:
    match = _VERSION_RE.search(value or "")
    return f"v{match.group(1)}" if match else None


def _text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return None if text.lower() in {"", "null", "none", "~"} else text


def _coerce(value: str) -> Any:
    text = value.strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in {'"', "'"}:
        return text[1:-1]

    lowered = text.lower()
    if lowered in {"null", "none", "~"}:
        return None
    if lowered in {"true", "false"}:
        return lowered == "true"
    if re.fullmatch(r"-?\d+", text):
        return int(text)
    if re.fullmatch(r"-?\d+\.\d+", text):
        return float(text)
    return text
