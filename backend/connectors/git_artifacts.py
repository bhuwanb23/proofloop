"""Normalized Git artifacts — the universal code-reality domain model.

Git is not treated as "a repository". It is treated as a collection of verifiable
artifacts:

* ``CommitArtifact`` — a commit (hash, author, timestamp, message, files)
* ``FileArtifact``   — the state of one file (exists, last modified, checksum)
* ``DiffArtifact``   — an actual code change (file, added/removed lines, diff)
* ``RepositoryArtifact`` — the normalized snapshot the verifier reasons over

Fixture payloads and live ``git`` output are both reduced to the same payload
shape, so the verification engine never sees raw Git output.
"""

from __future__ import annotations

import posixpath
import re
from collections.abc import Iterable
from typing import Any

from pydantic import BaseModel, Field

CODE_EXTENSIONS = {
    ".c",
    ".cc",
    ".cpp",
    ".cs",
    ".go",
    ".h",
    ".hpp",
    ".java",
    ".js",
    ".jsx",
    ".kt",
    ".kts",
    ".mjs",
    ".php",
    ".py",
    ".pyi",
    ".rb",
    ".rs",
    ".scala",
    ".sh",
    ".sql",
    ".svelte",
    ".swift",
    ".ts",
    ".tsx",
    ".vue",
}

CODE_FILENAMES = {
    "dockerfile",
    "makefile",
    "procfile",
    "gemfile",
    "rakefile",
}

DOC_EXTENSIONS = {".adoc", ".md", ".markdown", ".rst", ".txt"}

DOC_FILENAMES = {
    "changelog",
    "code_of_conduct",
    "contributing",
    "license",
    "readme",
    "security",
}

DOC_DIRECTORIES = {"doc", "docs", "documentation"}

# Directories that carry no product meaning when matching a fix claim to a file.
_GENERIC_PATH_TOKENS = {
    "app",
    "apps",
    "backend",
    "frontend",
    "lib",
    "libs",
    "pkg",
    "service",
    "services",
    "src",
    "test",
    "tests",
    "internal",
}

# Words that describe the *claim* rather than the subject of the fix.
FIX_STOPWORDS = {
    "a",
    "an",
    "and",
    "also",
    "as",
    "at",
    "been",
    "bug",
    "bugs",
    "by",
    "corrected",
    "correctly",
    "crash",
    "defect",
    "error",
    "errors",
    "fix",
    "fixed",
    "fixes",
    "fixing",
    "for",
    "from",
    "has",
    "have",
    "in",
    "into",
    "is",
    "issue",
    "issues",
    "it",
    "its",
    "my",
    "now",
    "of",
    "on",
    "or",
    "our",
    "patched",
    "problem",
    "regression",
    "resolved",
    "so",
    "that",
    "the",
    "then",
    "this",
    "to",
    "vulnerability",
    "was",
    "we",
    "were",
    "with",
}

_STATUS_ALIASES = {
    "add": "added",
    "added": "added",
    "copied": "added",
    "created": "added",
    "new": "added",
    "a": "added",
    "changed": "modified",
    "m": "modified",
    "modified": "modified",
    "renamed": "modified",
    "r": "modified",
    "updated": "modified",
    "d": "deleted",
    "deleted": "deleted",
    "removed": "deleted",
    "unchanged": "unchanged",
    "missing": "missing",
    "unknown": "unknown",
}

_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9]*")
_SEPARATOR_RE = re.compile(r"[^a-z0-9]+")


def normalize_path(path: Any) -> str:
    """Normalize a repository path for comparison (posix, no leading ``./``)."""
    text = str(path or "").strip().replace("\\", "/")
    while text.startswith("./"):
        text = text[2:]
    return text.strip("/")


def path_key(path: Any) -> str:
    """Case-insensitive identity for a repository path."""
    return normalize_path(path).lower()


def normalize_change_status(value: Any) -> str:
    """Map Git status spellings to ``added`` / ``modified`` / ``deleted``."""
    text = str(value or "").strip().lower()
    return _STATUS_ALIASES.get(text, text or "unknown")


def is_documentation(path: Any) -> bool:
    """Return True when a path is documentation rather than code."""
    normalized = path_key(path)
    if not normalized:
        return False
    parts = normalized.split("/")
    if any(part in DOC_DIRECTORIES for part in parts[:-1]):
        return True
    name, extension = posixpath.splitext(parts[-1])
    return extension in DOC_EXTENSIONS or name in DOC_FILENAMES


def is_code_file(path: Any) -> bool:
    """Return True when a changed path is source code (not docs/config)."""
    normalized = path_key(path)
    if not normalized or is_documentation(normalized):
        return False
    name, extension = posixpath.splitext(posixpath.basename(normalized))
    return extension in CODE_EXTENSIONS or name in CODE_FILENAMES


def resolve_path(
    claimed: Any, candidates: Iterable[Any]
) -> tuple[str | None, int]:
    """Resolve a claimed path against actual paths.

    Matching is exact, then suffix (``auth.py`` -> ``src/auth.py``), then
    basename. Returns the matched candidate and how many candidates matched, so
    the verifier can lower confidence when a claim is ambiguous.
    """
    key = path_key(claimed)
    if not key:
        return None, 0
    pool = [normalize_path(candidate) for candidate in candidates if normalize_path(candidate)]

    exact = [candidate for candidate in pool if path_key(candidate) == key]
    if exact:
        return exact[0], len(exact)

    suffix = [candidate for candidate in pool if path_key(candidate).endswith("/" + key)]
    if suffix:
        return suffix[0], len(suffix)

    basename = posixpath.basename(key)
    by_name = [
        candidate for candidate in pool if posixpath.basename(path_key(candidate)) == basename
    ]
    if by_name:
        return by_name[0], len(by_name)

    return None, 0


def claimed_paths(claim: Any) -> list[str]:
    """Return every file path a claim names, in order, without duplicates."""
    entities = getattr(claim, "entities", {}) or {}
    raw: list[Any] = []

    for key in ("file", "path", "target"):
        value = entities.get(key)
        if isinstance(value, str) and value.strip():
            raw.append(value)

    for key in ("files", "expected_files", "paths"):
        value = entities.get(key)
        if isinstance(value, str):
            raw.append(value)
        elif isinstance(value, (list, tuple, set)):
            raw.extend(item for item in value if str(item).strip())

    resolved: list[str] = []
    seen: set[str] = set()
    for item in raw:
        normalized = normalize_path(item)
        key = normalized.lower()
        if normalized and key not in seen:
            seen.add(key)
            resolved.append(normalized)
    return resolved


def topic_tokens(claim: Any) -> set[str]:
    """Extract the subject of a claim ("authentication" from "auth bug fixed")."""
    parts = [getattr(claim, "text", "") or ""]
    entities = getattr(claim, "entities", {}) or {}
    for key in ("component", "module", "area", "feature", "subsystem"):
        value = entities.get(key)
        if isinstance(value, str):
            parts.append(value)

    tokens: set[str] = set()
    for part in parts:
        for token in _TOKEN_RE.findall(part.lower()):
            if len(token) >= 3 and token not in FIX_STOPWORDS:
                tokens.add(token)
    return tokens


def path_tokens(path: Any) -> set[str]:
    """Tokenize a path, ignoring extensions and generic directories."""
    normalized = path_key(path)
    name, _ = posixpath.splitext(posixpath.basename(normalized))
    directory = posixpath.dirname(normalized)

    tokens = {token for token in _SEPARATOR_RE.split(name) if len(token) >= 3}
    for part in _SEPARATOR_RE.split(directory):
        if len(part) >= 3 and part not in _GENERIC_PATH_TOKENS:
            tokens.add(part)
    return tokens - FIX_STOPWORDS


def message_tokens(message: Any) -> set[str]:
    """Tokenize a commit message for corroboration."""
    return {
        token
        for token in _TOKEN_RE.findall(str(message or "").lower())
        if len(token) >= 3 and token not in FIX_STOPWORDS
    }


def tokens_overlap(left: set[str], right: set[str]) -> bool:
    """Return True when two token sets share a word or a stem (auth/authn)."""
    for first in left:
        for second in right:
            if first == second:
                return True
            if min(len(first), len(second)) >= 3 and (
                first.startswith(second) or second.startswith(first)
            ):
                return True
    return False


class CommitArtifact(BaseModel):
    """A commit — one verifiable point in repository history."""

    artifact_type: str = "commit"
    commit_hash: str
    author: str = ""
    timestamp: str | None = None
    message: str = ""
    files: list[str] = Field(default_factory=list)
    parents: list[str] = Field(default_factory=list)

    @property
    def short_hash(self) -> str:
        return self.commit_hash[:12]


class FileArtifact(BaseModel):
    """The state of one file at the verified revision."""

    artifact_type: str = "file"
    path: str
    exists: bool = True
    last_modified: str | None = None
    checksum: str | None = None
    status: str = "unchanged"  # added | modified | deleted | unchanged | missing


class DiffArtifact(BaseModel):
    """An actual code change."""

    artifact_type: str = "diff"
    file: str
    status: str = "modified"  # added | modified | deleted
    lines_added: int = 0
    lines_removed: int = 0
    diff: str = ""
    is_code: bool = False


class RepositoryArtifact(BaseModel):
    """The normalized repository reality a Git claim is checked against."""

    artifact_id: str
    artifact_type: str = "repository"
    repository: str = ""
    head: str | None = None
    branch: str | None = None
    range: str = ""
    commits: list[CommitArtifact] = Field(default_factory=list)
    files: list[FileArtifact] = Field(default_factory=list)
    diffs: list[DiffArtifact] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)

    @property
    def changed_paths(self) -> list[str]:
        """Every path touched in the verification window."""
        paths: list[str] = []
        seen: set[str] = set()
        for diff in self.diffs:
            key = diff.file.lower()
            if key not in seen:
                seen.add(key)
                paths.append(diff.file)
        return paths

    @property
    def code_diffs(self) -> list[DiffArtifact]:
        return [diff for diff in self.diffs if diff.is_code]

    def diff_for(self, path: Any) -> DiffArtifact | None:
        key = path_key(path)
        for diff in self.diffs:
            if path_key(diff.file) == key:
                return diff
        return None

    def file_for(self, path: Any) -> FileArtifact | None:
        key = path_key(path)
        for artifact in self.files:
            if path_key(artifact.path) == key:
                return artifact
        return None

    def commit_for(self, ref: Any) -> CommitArtifact | None:
        """Find a commit by full hash or unambiguous prefix."""
        target = str(ref or "").strip().lower()
        if not target:
            return None
        for commit in self.commits:
            if commit.commit_hash.lower() == target:
                return commit
        for commit in self.commits:
            if commit.commit_hash.lower().startswith(target):
                return commit
        return None

    def commits_touching(self, path: Any) -> list[CommitArtifact]:
        """Commits in the window that changed a path."""
        matched: list[CommitArtifact] = []
        for commit in self.commits:
            resolved, _ = resolve_path(path, commit.files)
            if resolved is not None:
                matched.append(commit)
        return matched


def _as_text(value: Any) -> str:
    return str(value) if value not in (None, "") else ""


def _as_int(value: Any) -> int:
    if isinstance(value, bool) or value is None:
        return 0
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _parse_commit(raw: dict[str, Any]) -> CommitArtifact | None:
    commit_hash = _as_text(raw.get("commit_hash") or raw.get("hash") or raw.get("commit"))
    if not commit_hash:
        return None
    files = raw.get("files")
    parents = raw.get("parents")
    return CommitArtifact(
        commit_hash=commit_hash,
        author=_as_text(raw.get("author")),
        timestamp=_as_text(raw.get("timestamp") or raw.get("date")) or None,
        message=_as_text(raw.get("message") or raw.get("subject")),
        files=[normalize_path(item) for item in files] if isinstance(files, list) else [],
        parents=[_as_text(item) for item in parents] if isinstance(parents, list) else [],
    )


def _parse_diff(raw: dict[str, Any]) -> DiffArtifact | None:
    path = normalize_path(raw.get("file") or raw.get("path"))
    if not path:
        return None
    return DiffArtifact(
        file=path,
        status=normalize_change_status(raw.get("status") or raw.get("change")),
        lines_added=_as_int(raw.get("lines_added") or raw.get("added")),
        lines_removed=_as_int(raw.get("lines_removed") or raw.get("removed")),
        diff=_as_text(raw.get("diff")),
        is_code=is_code_file(path),
    )


def _parse_file(path: str, raw: Any, status: str) -> FileArtifact:
    data = raw if isinstance(raw, dict) else {}
    exists = data.get("exists")
    if exists is None:
        exists = status not in {"deleted", "missing"}
    return FileArtifact(
        path=normalize_path(path),
        exists=bool(exists),
        last_modified=_as_text(data.get("last_modified") or data.get("modified_at")) or None,
        checksum=_as_text(data.get("checksum") or data.get("sha256")) or None,
        status=normalize_change_status(data.get("status") or status),
    )


def build_repository_artifact(
    payload: dict[str, Any], *, fallback_id: str = "unknown"
) -> RepositoryArtifact:
    """Normalize a raw repository payload into a ``RepositoryArtifact``."""
    repository = payload.get("repository")
    repository = repository if isinstance(repository, dict) else {}
    head = _as_text(repository.get("head") or payload.get("head")) or None
    branch = _as_text(repository.get("branch")) or None

    raw_commits = payload.get("commits")
    commits: list[CommitArtifact] = []
    for item in raw_commits if isinstance(raw_commits, list) else []:
        if isinstance(item, dict):
            commit = _parse_commit(item)
            if commit is not None:
                commits.append(commit)

    raw_changes = payload.get("changes")
    diffs: list[DiffArtifact] = []
    seen: set[str] = set()
    for item in raw_changes if isinstance(raw_changes, list) else []:
        if not isinstance(item, dict):
            continue
        diff = _parse_diff(item)
        if diff is None or path_key(diff.file) in seen:
            continue
        seen.add(path_key(diff.file))
        diffs.append(diff)

    statuses = {path_key(diff.file): diff.status for diff in diffs}
    files: list[FileArtifact] = []
    seen_files: set[str] = set()

    raw_files = payload.get("files")
    if isinstance(raw_files, dict):
        raw_files = [
            {"path": path, **(value if isinstance(value, dict) else {"exists": value})}
            for path, value in raw_files.items()
        ]
    if isinstance(raw_files, list):
        for item in raw_files:
            if not isinstance(item, dict):
                continue
            path = normalize_path(item.get("path") or item.get("file"))
            if not path or path_key(path) in seen_files:
                continue
            seen_files.add(path_key(path))
            files.append(_parse_file(path, item, statuses.get(path_key(path), "unchanged")))

    for diff in diffs:
        key = path_key(diff.file)
        if key in seen_files:
            continue
        seen_files.add(key)
        files.append(_parse_file(diff.file, {}, diff.status))

    artifact_id = f"git:{head[:12]}" if head else f"git:{fallback_id}"
    return RepositoryArtifact(
        artifact_id=artifact_id,
        repository=_as_text(repository.get("path")),
        head=head,
        branch=branch,
        range=_as_text(payload.get("range")),
        commits=commits,
        files=files,
        diffs=diffs,
        metadata={
            "range": _as_text(payload.get("range")),
            "repository": _as_text(repository.get("path")),
            "head": head,
            "branch": branch,
        },
    )
