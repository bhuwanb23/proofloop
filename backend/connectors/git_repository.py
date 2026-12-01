"""Golden Git repository — a spec plus a deterministic materializer.

The repository is stored as a JSON *spec* rather than a nested ``.git`` folder, so
the project history stays clean and the fixture is reviewable. Tests (and the
demo helper script) materialize it into a temporary directory with real commits.

The resulting repository is crafted for Stage 3.6 validation:

* an initial scaffold commit,
* a documentation-only commit,
* a real code fix commit that touches ``auth.py`` and its test.

That history exercises commit retrieval, diff retrieval, file state retrieval,
missing changes, wrong files, partial fixes and state drift.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SPEC = PROJECT_ROOT / "demo" / "repos" / "golden_repo.json"

_AUTHOR_RE = re.compile(r"^(?P<name>[^<]+?)\s*<(?P<email>[^>]+)>$")


class RepositorySpecError(Exception):
    """Raised when the golden repository cannot be built."""


def load_repository_spec(path: str | Path = DEFAULT_SPEC) -> dict[str, Any]:
    """Load and minimally validate a repository spec."""
    spec_path = Path(path)
    if not spec_path.is_file():
        raise RepositorySpecError(f"repository spec not found: {spec_path}")
    try:
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        raise RepositorySpecError(f"invalid repository spec: {exc}") from exc

    commits = spec.get("commits")
    if not isinstance(commits, list) or not commits:
        raise RepositorySpecError("repository spec must define at least one commit")
    for index, commit in enumerate(commits):
        if not isinstance(commit, dict) or not str(commit.get("message", "")).strip():
            raise RepositorySpecError(f"commit {index} is missing a message")
        files = commit.get("files", {})
        if not isinstance(files, dict):
            raise RepositorySpecError(f"commit {index} files must be an object")
    return spec


def materialize_repository(
    spec: dict[str, Any],
    target: str | Path,
    git_bin: str = "git",
) -> Path:
    """Create a real git repository at ``target`` from ``spec``."""
    if shutil.which(git_bin) is None:
        raise RepositorySpecError("git is not installed")

    destination = Path(target)
    destination.mkdir(parents=True, exist_ok=True)

    _git(git_bin, destination, "init", "-q")
    branch = str(spec.get("branch") or "main")
    _git(git_bin, destination, "checkout", "-q", "-b", branch)

    for commit in spec["commits"]:
        for relative, content in (commit.get("files") or {}).items():
            path = _safe_path(destination, relative)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(str(content), encoding="utf-8", newline="\n")
        for relative in commit.get("remove") or []:
            path = _safe_path(destination, relative)
            if path.exists():
                path.unlink()

        _git(git_bin, destination, "add", "-A")
        name, email = _author(commit.get("author"), spec.get("author"))
        timestamp = str(commit.get("timestamp") or "2026-01-01T00:00:00+00:00")
        env = {
            **os.environ,
            "GIT_AUTHOR_NAME": name,
            "GIT_AUTHOR_EMAIL": email,
            "GIT_COMMITTER_NAME": name,
            "GIT_COMMITTER_EMAIL": email,
            "GIT_AUTHOR_DATE": timestamp,
            "GIT_COMMITTER_DATE": timestamp,
        }
        args = [git_bin, "commit", "-q", "-m", str(commit["message"])]
        if commit.get("allow_empty"):
            args.append("--allow-empty")
        _run(args, destination, env)

    return destination


def materialize_golden_repository(
    target: str | Path, spec_path: str | Path = DEFAULT_SPEC
) -> Path:
    """Materialize the shipped golden repository spec."""
    return materialize_repository(load_repository_spec(spec_path), target)


def _author(commit_author: Any, spec_author: Any) -> tuple[str, str]:
    raw = str(commit_author or spec_author or "ProofLoop <proof@proofloop.dev>")
    match = _AUTHOR_RE.match(raw.strip())
    if match:
        return match.group("name").strip(), match.group("email").strip()
    return raw.strip(), "proof@proofloop.dev"


def _safe_path(root: Path, relative: Any) -> Path:
    candidate = (root / str(relative)).resolve()
    try:
        candidate.relative_to(root.resolve())
    except ValueError as exc:
        raise RepositorySpecError(f"path escapes repository: {relative}") from exc
    return candidate


def _git(git_bin: str, cwd: Path, *args: str) -> None:
    _run([git_bin, *args], cwd, os.environ.copy())


def _run(args: list[str], cwd: Path, env: dict[str, str]) -> None:
    try:
        completed = subprocess.run(  # noqa: S603 - fixed git command list
            args,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise RepositorySpecError(f"git failed: {exc}") from exc
    if completed.returncode != 0:
        raise RepositorySpecError(
            f"git {' '.join(args[1:])} failed: {completed.stderr.strip() or completed.returncode}"
        )
