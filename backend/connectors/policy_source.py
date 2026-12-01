"""Policy sources — versioned policy documents used as evidence.

The MVP source is a directory of versioned policy documents (Markdown, JSON or
YAML). It is deterministic and offline: the same directory always produces the
same active policy. A production deployment can mount a policy directory or
replace this source without changing the connector contract.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel

from backend.connectors.fixtures import resolve_root

POLICY_DIR = "policies"

SUPPORTED_SUFFIXES = {
    ".md": "markdown",
    ".markdown": "markdown",
    ".json": "json",
    ".yaml": "yaml",
    ".yml": "yaml",
}


class PolicyDocument(BaseModel):
    """A raw policy document read from a source (no parsing yet)."""

    ref: str
    text: str
    format: str


class DirectoryPolicySource:
    """Read every supported policy document from a directory."""

    def __init__(self, root: str | Path | None = None, policy_dir: str = POLICY_DIR) -> None:
        self.root = resolve_root(root)
        self.policy_dir = policy_dir

    @property
    def path(self) -> Path:
        return self.root / self.policy_dir

    def documents(self) -> list[PolicyDocument]:
        if not self.path.is_dir():
            return []

        documents: list[PolicyDocument] = []
        for path in sorted(self.path.iterdir()):
            if not path.is_file():
                continue
            fmt = SUPPORTED_SUFFIXES.get(path.suffix.lower())
            if fmt is None:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except OSError:
                continue
            documents.append(
                PolicyDocument(
                    ref=path.relative_to(self.root).as_posix(),
                    text=text,
                    format=fmt,
                )
            )
        return documents


def build_policy_source(
    fixtures_root: str | Path | None = None, policy_dir: str = POLICY_DIR
) -> DirectoryPolicySource:
    """Build the default versioned policy source."""
    return DirectoryPolicySource(fixtures_root, policy_dir)
