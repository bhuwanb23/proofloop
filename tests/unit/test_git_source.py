"""Repository tests — real read-only git retrieval and verification.

These tests materialize the golden repository spec with real ``git`` commits and
exercise ``LocalGitSource`` end to end. They are skipped when git is unavailable.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from backend.connectors.git import GitConnector
from backend.connectors.git_repository import materialize_golden_repository
from backend.connectors.git_source import LocalGitSource
from backend.connectors.testing import build_claim
from backend.core.taxonomy import FailureType, VerificationStatus

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git is required")


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    return materialize_golden_repository(tmp_path / "golden-repo")


@pytest.fixture()
def connector(repo: Path) -> GitConnector:
    return GitConnector(repo_path=str(repo))


def snapshot(repo: Path) -> dict:
    return LocalGitSource(repo).snapshot(build_claim("file.modify", {"file": "auth.py"}))


def test_commit_retrieval(repo: Path) -> None:
    payload = snapshot(repo)
    head = payload["repository"]["head"]
    assert head
    assert len(head) == 40
    assert payload["commits"][0]["hash"] == head
    assert payload["commits"][0]["message"] == "fix: reject expired auth tokens"
    assert payload["commits"][0]["author"] == "coding-agent"
    assert "auth.py" in payload["commits"][0]["files"]


def test_diff_retrieval(repo: Path) -> None:
    payload = snapshot(repo)
    changes = {change["file"]: change for change in payload["changes"]}
    assert set(changes) == {"auth.py", "tests/test_auth.py"}
    assert changes["auth.py"]["status"] == "modified"
    assert changes["auth.py"]["lines_added"] > 0
    assert "is_authenticated" in changes["auth.py"]["diff"]


def test_file_state_retrieval(repo: Path) -> None:
    payload = snapshot(repo)
    states = {path: state for path, state in payload["files"].items()}
    assert states["auth.py"]["exists"] is True
    assert states["auth.py"]["status"] == "modified"
    assert states["auth.py"]["checksum"].startswith("sha256:")
    assert states["auth.py"]["last_modified"]


def test_file_modification_verified(connector: GitConnector) -> None:
    result = connector.run(build_claim("file.modify", {"file": "auth.py"}))
    assert result.status == VerificationStatus.VERIFIED
    assert result.reason_code == "VERIFIED"
    assert result.evidence["lines_added"] > 0


def test_commit_verified(connector: GitConnector, repo: Path) -> None:
    head = snapshot(repo)["repository"]["head"]
    result = connector.run(build_claim("commit.create", {"commit": head[:7]}))
    assert result.status == VerificationStatus.VERIFIED
    assert result.evidence["commit_hash"] == head


def test_working_tree_creation_verified(connector: GitConnector, repo: Path) -> None:
    (repo / "validator.py").write_text(
        "def validate(value: str) -> bool:\n    return bool(value)\n", encoding="utf-8"
    )
    result = connector.run(build_claim("file.create", {"file": "validator.py"}))
    assert result.status == VerificationStatus.VERIFIED
    assert result.evidence["change_status"] == "added"


def test_working_tree_deletion_verified(connector: GitConnector, repo: Path) -> None:
    (repo / "README.md").unlink()
    result = connector.run(build_claim("file.delete", {"file": "README.md"}))
    assert result.status == VerificationStatus.VERIFIED


def test_wrong_file_detected(connector: GitConnector) -> None:
    result = connector.run(build_claim("file.modify", {"file": "refund_service.py"}))
    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.WRONG_ARTIFACT
    assert result.reason_code == "WRONG_FILE"
    assert "auth.py" in result.evidence["changed_files"]


def test_state_drift_detected(connector: GitConnector, repo: Path) -> None:
    (repo / "auth.py").unlink()
    result = connector.run(build_claim("file.modify", {"file": "auth.py"}))
    assert result.status == VerificationStatus.STALE
    assert result.failure_type == FailureType.STATE_DRIFT
    assert result.reason_code == "REVERTED_CHANGE"


def test_bug_fix_wrong_subject(connector: GitConnector) -> None:
    result = connector.run(
        build_claim("bug.fix", {}, text="Refund rounding bug fixed.")
    )
    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "WRONG_FILE"


def test_missing_repository_is_isolated(tmp_path: Path) -> None:
    connector = GitConnector(repo_path=str(tmp_path / "does-not-exist"))
    result = connector.run(build_claim("file.modify", {"file": "auth.py"}))
    assert result.status == VerificationStatus.UNKNOWN
    assert "git repository not found" in result.reason
