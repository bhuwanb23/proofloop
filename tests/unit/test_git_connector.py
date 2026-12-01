"""Git connector tests."""

from __future__ import annotations

import json
from pathlib import Path

from backend.connectors.git import GitConnector
from backend.connectors.testing import build_claim
from backend.core.taxonomy import FailureType, VerificationStatus


def write_fixtures(
    root: Path, files: list[str], entries: list[dict], commit: str = "abc1234"
) -> str:
    artifacts = root / "artifacts"
    artifacts.mkdir(parents=True, exist_ok=True)
    (artifacts / "git_commit.json").write_text(
        json.dumps({"commit": commit, "files_changed": files}), encoding="utf-8"
    )
    outbox = root / "repo-fixture" / "outbox"
    outbox.mkdir(parents=True, exist_ok=True)
    (outbox / "sent-log.json").write_text(json.dumps({"entries": entries}), encoding="utf-8")
    return str(root)


def test_file_change_verified(tmp_path: Path) -> None:
    root = write_fixtures(tmp_path, ["auth.py"], [])
    claim = build_claim("file.modify", {"file": "auth.py"})
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.VERIFIED


def test_file_change_missing(tmp_path: Path) -> None:
    root = write_fixtures(tmp_path, ["README.md"], [])
    claim = build_claim("file.modify", {"file": "auth.py"})
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.MISSING_ARTIFACT


def test_commit_verified(tmp_path: Path) -> None:
    root = write_fixtures(tmp_path, [], [], commit="abc1234")
    claim = build_claim("commit.create", {"commit": "abc1234"})
    assert GitConnector(root).run(claim).status == VerificationStatus.VERIFIED


def test_notification_delivered(tmp_path: Path) -> None:
    root = write_fixtures(
        tmp_path,
        [],
        [{"to": "a@b.com", "status": "delivered", "template": "refund_confirmation"}],
    )
    claim = build_claim("email.send", {"recipient": "a@b.com"})
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.VERIFIED


def test_notification_missing(tmp_path: Path) -> None:
    root = write_fixtures(tmp_path, [], [{"to": "other@b.com", "status": "delivered"}])
    claim = build_claim("email.send", {"recipient": "a@b.com"})
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.MISSING_ARTIFACT


def test_notification_bounced(tmp_path: Path) -> None:
    root = write_fixtures(tmp_path, [], [{"to": "a@b.com", "status": "bounced"}])
    claim = build_claim("email.send", {"recipient": "a@b.com"})
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.WRONG_ARTIFACT
