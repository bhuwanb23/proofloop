"""Git reality sources — fixture snapshots and a read-only local repository.

Both sources return the *same raw payload shape*; normalization happens in
``git_artifacts.build_repository_artifact``. The verification engine therefore
never sees fixture JSON or ``git`` output.

The local source is strictly read-only: it only runs ``rev-parse``, ``log``,
``show``, ``diff``, ``status`` and ``cat-file``. It never stages, commits,
checks out or writes to the repository.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from abc import ABC, abstractmethod
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from backend.claim_intelligence.ontology import ClaimAction
from backend.claim_intelligence.schema import StructuredClaim
from backend.connectors.base import ConnectorError
from backend.connectors.fixtures import read_json, resolve_root
from backend.connectors.git_artifacts import claimed_paths, normalize_path, path_key

REPOSITORY_FIXTURE = "artifacts/git_repository.json"
LEGACY_FIXTURE = "artifacts/git_commit.json"
SENT_LOG_FIXTURE = "repo-fixture/outbox/sent-log.json"

DEFAULT_RANGE = "HEAD~1..HEAD"
MAX_COMMITS = 10
MAX_CHANGED_FILES = 25
MAX_DIFF_CHARS = 4000
MAX_CHECKSUM_BYTES = 1_000_000
GIT_TIMEOUT_SECONDS = 20

NOTIFICATION_ACTIONS = {
    ClaimAction.EMAIL_SEND.value,
    ClaimAction.NOTIFICATION_SEND.value,
    ClaimAction.MESSAGE_SEND.value,
}

_SAFE_REF = re.compile(r"^[0-9a-zA-Z][0-9a-zA-Z._/-]{0,80}$")
_STATUS_CODES = {
    "A": "added",
    "C": "added",
    "D": "deleted",
    "M": "modified",
    "R": "modified",
    "T": "modified",
    "U": "modified",
    "?": "added",
}


class GitSource(ABC):
    """A source of repository reality."""

    kind: str = "unknown"
    ref: str = ""

    @abstractmethod
    def snapshot(self, claim: StructuredClaim) -> dict[str, Any] | None:
        """Return the raw repository payload, or None when unavailable."""


class FixtureGitSource(GitSource):
    """Deterministic offline source used by the demo and the golden tests."""

    kind = "fixture"

    def __init__(
        self,
        fixtures_root: str | None = None,
        repository_fixture: str = REPOSITORY_FIXTURE,
        legacy_fixture: str = LEGACY_FIXTURE,
        sent_log_fixture: str = SENT_LOG_FIXTURE,
    ) -> None:
        self.fixtures_root = fixtures_root
        self.repository_fixture = repository_fixture
        self.legacy_fixture = legacy_fixture
        self.sent_log_fixture = sent_log_fixture

    def snapshot(self, claim: StructuredClaim) -> dict[str, Any] | None:
        if claim.claim_type in NOTIFICATION_ACTIONS:
            payload = read_json(self.fixtures_root, self.sent_log_fixture)
            if payload is None:
                return None
            self.ref = self.sent_log_fixture
            entries = payload.get("entries") if isinstance(payload, dict) else payload
            return {
                "repository": {"path": str(resolve_root(self.fixtures_root))},
                "range": self.sent_log_fixture,
                "commits": [],
                "changes": [],
                "files": {},
                "outbox": entries if isinstance(entries, list) else [],
            }

        payload = read_json(self.fixtures_root, self.repository_fixture)
        if isinstance(payload, dict):
            self.ref = self.repository_fixture
            return payload

        legacy = read_json(self.fixtures_root, self.legacy_fixture)
        if not isinstance(legacy, dict):
            return None
        self.ref = self.legacy_fixture
        return adapt_legacy_payload(legacy)


def adapt_legacy_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Adapt the Stage 3.1 ``git_commit.json`` fixture to the repository payload."""
    files = payload.get("files_changed")
    files = [normalize_path(item) for item in files] if isinstance(files, list) else []
    commit_hash = str(payload.get("commit") or "").strip()
    diff_text = payload.get("diff") if isinstance(payload.get("diff"), str) else ""

    changes = [
        {
            "file": path,
            "status": "modified",
            # The legacy fixture carries one diff for the whole commit; attach it
            # only when it unambiguously belongs to a single changed file.
            "diff": diff_text if len(files) == 1 else "",
        }
        for path in files
    ]
    commits = []
    if commit_hash:
        commits.append(
            {
                "hash": commit_hash,
                "author": payload.get("author", ""),
                "timestamp": payload.get("timestamp"),
                "message": payload.get("message", ""),
                "files": files,
            }
        )

    return {
        "repository": {"path": "legacy-fixture", "head": commit_hash or None},
        "range": DEFAULT_RANGE,
        "commits": commits,
        "changes": changes,
        "files": {path: {"exists": True, "status": "modified"} for path in files},
    }


class LocalGitSource(GitSource):
    """Read-only Git source over a real working tree."""

    kind = "local"

    def __init__(
        self,
        repo_path: str | Path,
        range: str = DEFAULT_RANGE,
        max_commits: int = MAX_COMMITS,
        sent_log_path: str = "outbox/sent-log.json",
        include_working_tree: bool = True,
    ) -> None:
        self.repo_path = Path(repo_path)
        self.range = range
        self.max_commits = max_commits
        self.sent_log_path = sent_log_path
        self.include_working_tree = include_working_tree
        self.ref = f"{self.repo_path}@{range}"

    def snapshot(self, claim: StructuredClaim) -> dict[str, Any] | None:
        if not self.repo_path.exists():
            raise ConnectorError(f"git repository not found: {self.repo_path}")

        if claim.claim_type in NOTIFICATION_ACTIONS:
            return self._sent_log_snapshot()

        head = self._git("rev-parse", "HEAD", allow_fail=True)
        branch = self._git("rev-parse", "--abbrev-ref", "HEAD", allow_fail=True)
        commits = self._commits()
        self._append_claimed_commit(claim, commits)
        changes = self._changes()
        files = self._file_states(claim, changes)

        return {
            "repository": {
                "path": str(self.repo_path),
                "head": head,
                "branch": branch,
            },
            "range": self.range,
            "commits": commits,
            "changes": changes,
            "files": files,
        }

    # ------------------------------------------------------------------ git

    def _git(self, *args: str, allow_fail: bool = False) -> str | None:
        try:
            completed = subprocess.run(  # noqa: S603 - fixed, read-only command set
                ["git", *args],
                cwd=str(self.repo_path),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=GIT_TIMEOUT_SECONDS,
                check=False,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise ConnectorError(f"git is unavailable: {exc}") from exc

        if completed.returncode != 0:
            if allow_fail:
                return None
            raise ConnectorError(
                f"git {' '.join(args)} failed: {completed.stderr.strip() or completed.returncode}"
            )
        return completed.stdout.strip()

    def _commits(self) -> list[dict[str, Any]]:
        output = self._git(
            "log",
            f"-n{self.max_commits}",
            "--no-renames",
            "--pretty=format:%H%x1f%an%x1f%aI%x1f%s",
            "--name-only",
            allow_fail=True,
        )
        if not output:
            return []

        commits: list[dict[str, Any]] = []
        current: dict[str, Any] | None = None
        for line in output.splitlines():
            if "\x1f" in line:
                parts = line.split("\x1f")
                if len(parts) < 4:
                    current = None
                    continue
                current = {
                    "hash": parts[0],
                    "author": parts[1],
                    "timestamp": parts[2],
                    "message": parts[3],
                    "files": [],
                }
                commits.append(current)
            elif line.strip() and current is not None:
                current["files"].append(line.strip())
        return commits

    def _append_claimed_commit(
        self, claim: StructuredClaim, commits: list[dict[str, Any]]
    ) -> None:
        """Make a claimed commit verifiable even when it is older than the window."""
        ref = _safe_ref(claim.entities.get("commit"))
        if ref is None:
            return
        if any(commit["hash"].startswith(ref) for commit in commits):
            return
        if self._git("cat-file", "-e", f"{ref}^{{commit}}", allow_fail=True) is None:
            return

        header = self._git(
            "show",
            "-s",
            "--no-renames",
            "--pretty=format:%H%x1f%an%x1f%aI%x1f%s",
            ref,
            allow_fail=True,
        )
        if not header or "\x1f" not in header:
            return
        parts = header.split("\x1f")
        if len(parts) < 4:
            return
        names = self._git(
            "show", "--name-only", "--format=", "--no-renames", ref, allow_fail=True
        )
        commits.append(
            {
                "hash": parts[0],
                "author": parts[1],
                "timestamp": parts[2],
                "message": parts[3],
                "files": [line.strip() for line in (names or "").splitlines() if line.strip()],
            }
        )

    def _changes(self) -> list[dict[str, Any]]:
        changes: dict[str, dict[str, Any]] = {}
        statuses: dict[str, str] = {}

        committed_range = self._committed_range()
        if committed_range is not None:
            numstat = self._git(
                "diff", "--numstat", "--no-renames", committed_range, allow_fail=True
            )
            self._collect_numstat(numstat, changes, statuses, diff_args=("diff", committed_range))
        else:
            numstat = self._git(
                "show", "--numstat", "--format=", "--no-renames", "HEAD", allow_fail=True
            )
            self._collect_numstat(numstat, changes, statuses, diff_args=("show", "--format=", "HEAD"))

        if self.include_working_tree:
            self._collect_working_tree(changes, statuses)

        return list(changes.values())[:MAX_CHANGED_FILES]

    def _committed_range(self) -> str | None:
        if ".." not in self.range:
            return self.range if self._git("rev-parse", "--verify", self.range, allow_fail=True) else None
        left = self.range.split("..", 1)[0]
        if not left:
            return self.range
        return self.range if self._git("rev-parse", "--verify", left, allow_fail=True) else None

    def _collect_numstat(
        self,
        output: str | None,
        changes: dict[str, dict[str, Any]],
        statuses: dict[str, str],
        *,
        diff_args: tuple[str, ...],
    ) -> None:
        for line in (output or "").splitlines():
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            added, removed, path = parts[0], parts[1], normalize_path(parts[2])
            if not path:
                continue
            status = "modified"
            if added == "-" and removed == "-":
                status = "binary"
            elif removed == "0" and added not in {"0", "-"}:
                status = "added"
            elif added == "0" and removed not in {"0", "-"}:
                status = "deleted"
            changes[path_key(path)] = {
                "file": path,
                "status": status,
                "lines_added": _as_int(added),
                "lines_removed": _as_int(removed),
                "diff": self._diff_text(diff_args, path),
            }
            statuses[path_key(path)] = status

    def _collect_working_tree(
        self, changes: dict[str, dict[str, Any]], statuses: dict[str, str]
    ) -> None:
        porcelain = self._git(
            "status", "--porcelain", "--untracked-files=all", "--no-renames", allow_fail=True
        )
        for line in (porcelain or "").splitlines():
            if len(line) < 4:
                continue
            code = line[:2]
            path = normalize_path(line[3:])
            if " -> " in path:
                path = normalize_path(path.split(" -> ", 1)[1])
            if not path:
                continue
            status = _STATUS_CODES.get((code[1] if code[1] != " " else code[0]).upper())
            if status is None:
                status = _STATUS_CODES.get(code[0].upper(), "modified")
            existing = changes.get(path_key(path))
            if existing is not None:
                existing["status"] = status
                statuses[path_key(path)] = status
                continue

            if code == "??":
                added = self._untracked_line_count(path)
                changes[path_key(path)] = {
                    "file": path,
                    "status": status,
                    "lines_added": added,
                    "lines_removed": 0,
                    "diff": self._untracked_excerpt(path),
                }
            else:
                changes[path_key(path)] = {
                    "file": path,
                    "status": status,
                    "lines_added": 0,
                    "lines_removed": 0,
                    "diff": self._diff_text(("diff", "HEAD"), path),
                }
            statuses[path_key(path)] = status

    def _diff_text(self, diff_args: tuple[str, ...], path: str) -> str:
        text = self._git(*diff_args, "--", path, allow_fail=True) or ""
        return text[:MAX_DIFF_CHARS]

    def _local_file(self, path: str) -> Path | None:
        """Resolve a repository-relative path without escaping the repository."""
        root = self.repo_path.resolve()
        candidate = (root / normalize_path(path)).resolve()
        try:
            candidate.relative_to(root)
        except ValueError:
            return None
        return candidate

    def _untracked_line_count(self, path: str) -> int:
        candidate = self._local_file(path)
        if candidate is None or not candidate.is_file():
            return 0
        try:
            return len(candidate.read_text(encoding="utf-8", errors="replace").splitlines())
        except OSError:
            return 0

    def _untracked_excerpt(self, path: str) -> str:
        candidate = self._local_file(path)
        if candidate is None or not candidate.is_file():
            return ""
        try:
            text = candidate.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return ""
        return "\n".join(f"+{line}" for line in text.splitlines()[:50])[:MAX_DIFF_CHARS]

    def _file_states(
        self, claim: StructuredClaim, changes: list[dict[str, Any]]
    ) -> dict[str, dict[str, Any]]:
        statuses = {path_key(change["file"]): change["status"] for change in changes}
        paths = [change["file"] for change in changes] + claimed_paths(claim)

        states: dict[str, dict[str, Any]] = {}
        for path in paths:
            normalized = normalize_path(path)
            key = path_key(normalized)
            if not normalized or key in states:
                continue

            candidate = self._local_file(normalized)
            exists = candidate is not None and candidate.is_file()
            status = statuses.get(key, "unchanged" if exists else "missing")
            states[key] = {
                "path": normalized,
                "exists": exists,
                "status": status,
                "last_modified": _modified_at(candidate) if exists else None,
                "checksum": _checksum(candidate) if exists else None,
            }
        return states

    def _sent_log_snapshot(self) -> dict[str, Any] | None:
        path = self.repo_path / self.sent_log_path
        if not path.is_file():
            return None
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return None
        entries = payload.get("entries") if isinstance(payload, dict) else payload
        return {
            "repository": {"path": str(self.repo_path)},
            "range": self.sent_log_path,
            "commits": [],
            "changes": [],
            "files": {},
            "outbox": entries if isinstance(entries, list) else [],
        }


def _safe_ref(ref: Any) -> str | None:
    text = str(ref or "").strip()
    if not text or not _SAFE_REF.fullmatch(text) or text.startswith("-"):
        return None
    return text


def _as_int(value: Any) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _modified_at(path: Path) -> str | None:
    try:
        return datetime.fromtimestamp(path.stat().st_mtime, UTC).isoformat()
    except OSError:
        return None


def _checksum(path: Path) -> str | None:
    try:
        if path.stat().st_size > MAX_CHECKSUM_BYTES:
            return None
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None
    return f"sha256:{digest}"


def build_git_source(
    fixtures_root: str | None = None,
    repo_path: str | None = None,
    range: str | None = None,
) -> GitSource:
    """Use a real repository when one is configured, otherwise the fixture."""
    resolved_repo = repo_path or os.getenv("GIT_REPO_PATH")
    if resolved_repo:
        return LocalGitSource(
            resolved_repo,
            range=range or os.getenv("GIT_RANGE", DEFAULT_RANGE),
        )
    return FixtureGitSource(fixtures_root)
