"""Git connector tests — file, commit, bug-fix and notification verification."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from backend.connectors.git import GitConnector
from backend.connectors.testing import build_claim
from backend.core.severity import SeverityBand
from backend.core.taxonomy import FailureType, VerificationStatus


def write_repository(
    root: Path,
    *,
    changes: list[dict[str, Any]] | None = None,
    files: dict[str, Any] | None = None,
    commits: list[dict[str, Any]] | None = None,
    head: str = "abc1234",
    range_: str = "HEAD~1..HEAD",
    outbox: list[dict[str, Any]] | None = None,
) -> str:
    artifacts = root / "artifacts"
    artifacts.mkdir(parents=True, exist_ok=True)
    (artifacts / "git_repository.json").write_text(
        json.dumps(
            {
                "repository": {"path": str(root), "head": head, "branch": "main"},
                "range": range_,
                "commits": commits or [],
                "changes": changes or [],
                "files": files or {},
            }
        ),
        encoding="utf-8",
    )
    if outbox is not None:
        outbox_dir = root / "repo-fixture" / "outbox"
        outbox_dir.mkdir(parents=True, exist_ok=True)
        (outbox_dir / "sent-log.json").write_text(
            json.dumps({"entries": outbox}), encoding="utf-8"
        )
    return str(root)


def modify(path: str, **overrides: Any) -> dict[str, Any]:
    change = {
        "file": path,
        "status": "modified",
        "lines_added": 4,
        "lines_removed": 1,
        "diff": f"diff --git a/{path} b/{path}\n+changed\n",
    }
    change.update(overrides)
    return change


def test_file_modification_verified(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        changes=[modify("auth.py")],
        files={"auth.py": {"exists": True}},
    )
    result = GitConnector(root).run(build_claim("file.modify", {"file": "auth.py"}))
    assert result.status == VerificationStatus.VERIFIED
    assert result.reason_code == "VERIFIED"
    assert result.confidence == 0.99
    assert result.evidence["lines_added"] == 4
    assert result.evidence["change_status"] == "modified"
    assert result.evidence["diff"]


def test_file_modification_wrong_file(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        changes=[modify("README.md")],
        files={"README.md": {"exists": True}, "auth.py": {"exists": True}},
    )
    result = GitConnector(root).run(build_claim("file.modify", {"file": "auth.py"}))
    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.WRONG_ARTIFACT
    assert result.reason_code == "WRONG_FILE"
    assert result.severity == SeverityBand.HIGH
    assert result.evidence["changed_files"] == ["README.md"]


def test_file_modification_without_change(tmp_path: Path) -> None:
    root = write_repository(tmp_path, files={"auth.py": {"exists": True}})
    result = GitConnector(root).run(build_claim("file.modify", {"file": "auth.py"}))
    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.MISSING_ARTIFACT
    assert result.reason_code == "NO_CHANGE"


def test_file_modification_when_file_is_absent(tmp_path: Path) -> None:
    root = write_repository(tmp_path, files={"auth.py": {"exists": False}})
    result = GitConnector(root).run(build_claim("file.modify", {"file": "auth.py"}))
    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "FILE_NOT_FOUND"


def test_file_creation_verified(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        changes=[{"file": "validator.py", "status": "added", "lines_added": 12}],
        files={"validator.py": {"exists": True}},
    )
    result = GitConnector(root).run(build_claim("file.create", {"file": "validator.py"}))
    assert result.status == VerificationStatus.VERIFIED
    assert result.evidence["change_status"] == "added"


def test_file_creation_not_created(tmp_path: Path) -> None:
    root = write_repository(tmp_path, files={"validator.py": {"exists": False}})
    result = GitConnector(root).run(build_claim("file.create", {"file": "validator.py"}))
    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "FILE_NOT_CREATED"
    assert result.failure_type == FailureType.MISSING_ARTIFACT


def test_file_creation_preexisting_file(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        changes=[modify("validator.py")],
        files={"validator.py": {"exists": True}},
    )
    result = GitConnector(root).run(build_claim("file.create", {"file": "validator.py"}))
    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "FILE_PREEXISTED"
    assert result.failure_type == FailureType.WRONG_ARTIFACT
    assert result.severity == SeverityBand.MEDIUM


def test_file_deletion_verified(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        changes=[{"file": "legacy.py", "status": "deleted", "lines_removed": 40}],
        files={"legacy.py": {"exists": False}},
    )
    result = GitConnector(root).run(build_claim("file.delete", {"file": "legacy.py"}))
    assert result.status == VerificationStatus.VERIFIED
    assert result.evidence["change_status"] == "deleted"


def test_file_deletion_still_present(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        changes=[modify("README.md")],
        files={"legacy.py": {"exists": True}},
    )
    result = GitConnector(root).run(build_claim("file.delete", {"file": "legacy.py"}))
    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "FILE_NOT_DELETED"
    assert result.failure_type == FailureType.MISSING_ARTIFACT


def test_state_drift_when_change_was_reverted(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        changes=[modify("auth.py")],
        files={"auth.py": {"exists": False}},
    )
    result = GitConnector(root).run(build_claim("file.modify", {"file": "auth.py"}))
    assert result.status == VerificationStatus.STALE
    assert result.failure_type == FailureType.STATE_DRIFT
    assert result.reason_code == "REVERTED_CHANGE"
    assert result.severity == SeverityBand.HIGH


def test_partial_file_completion(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        changes=[modify("auth.py")],
        files={"auth.py": {"exists": True}, "billing.py": {"exists": True}},
    )
    claim = build_claim("file.modify", {"files": ["auth.py", "billing.py"]})
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.PARTIAL
    assert result.failure_type == FailureType.PARTIAL_COMPLETION
    assert result.reason_code == "PARTIAL_CHANGE"
    assert result.evidence["missing_files"] == ["billing.py"]


def test_commit_verified_by_prefix(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        commits=[
            {"hash": "abc1234def5678", "message": "fix: auth", "files": ["auth.py"]}
        ],
        head="abc1234def5678",
    )
    result = GitConnector(root).run(build_claim("commit.create", {"commit": "abc1234"}))
    assert result.status == VerificationStatus.VERIFIED
    assert result.reason_code == "VERIFIED"
    assert result.confidence == 0.95
    assert result.evidence["message"] == "fix: auth"


def test_commit_missing(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        commits=[{"hash": "abc1234def5678", "message": "fix: auth", "files": []}],
        head="abc1234def5678",
    )
    result = GitConnector(root).run(build_claim("commit.create", {"commit": "9f8e7d6"}))
    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.MISSING_ARTIFACT
    assert result.reason_code == "COMMIT_NOT_FOUND"
    assert result.severity == SeverityBand.HIGH


def test_commit_claim_without_hash_checks_head(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        commits=[{"hash": "abc1234def5678", "message": "fix: auth", "files": []}],
        head="abc1234def5678",
    )
    result = GitConnector(root).run(build_claim("commit.create", {}))
    assert result.status == VerificationStatus.VERIFIED
    assert result.confidence == 0.90


def test_commit_claim_when_no_commits_exist(tmp_path: Path) -> None:
    root = write_repository(tmp_path, head="", commits=[])
    result = GitConnector(root).run(build_claim("commit.create", {"commit": "abc1234"}))
    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "COMMIT_NOT_FOUND"


def test_bug_fix_without_any_change(tmp_path: Path) -> None:
    root = write_repository(tmp_path, files={"auth.py": {"exists": True}})
    claim = build_claim("bug.fix", {}, text="The authentication bug is fixed.")
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.MISSING_ARTIFACT
    assert result.reason_code == "MISSING_CODE_CHANGE"
    assert result.severity == SeverityBand.CRITICAL


def test_bug_fix_documentation_only(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        changes=[modify("README.md")],
        files={"README.md": {"exists": True}},
        commits=[{"hash": "abc1234", "message": "docs: refund copy", "files": ["README.md"]}],
    )
    claim = build_claim("bug.fix", {}, text="Authentication bug fixed.")
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "DOCS_ONLY_COMMIT"
    assert result.failure_type == FailureType.WRONG_ARTIFACT
    assert result.severity == SeverityBand.MEDIUM


def test_bug_fix_wrong_code_file(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        changes=[modify("billing.py")],
        files={"billing.py": {"exists": True}},
        commits=[{"hash": "abc1234", "message": "feat: billing", "files": ["billing.py"]}],
    )
    claim = build_claim("bug.fix", {}, text="Authentication bug fixed.")
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "WRONG_FILE"
    assert result.severity == SeverityBand.CRITICAL


def test_bug_fix_is_partial_until_corroborated(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        changes=[modify("refund_service.py")],
        files={"refund_service.py": {"exists": True}},
        commits=[
            {"hash": "abc1234", "message": "chore: tidy helpers", "files": ["refund_service.py"]}
        ],
    )
    claim = build_claim("bug.fix", {}, text="Refund bug fixed.")
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.PARTIAL
    assert result.failure_type == FailureType.PARTIAL_COMPLETION
    assert result.reason_code == "AMBIGUOUS_FIX"
    assert result.severity == SeverityBand.MEDIUM
    assert result.confidence == 0.75
    assert result.evidence["matched_files"] == ["refund_service.py"]


def test_bug_fix_verified_by_commit_message(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        changes=[modify("refund_service.py")],
        files={"refund_service.py": {"exists": True}},
        commits=[
            {
                "hash": "abc1234",
                "message": "fix: refund rounding error",
                "files": ["refund_service.py"],
            }
        ],
    )
    claim = build_claim("bug.fix", {}, text="Refund bug fixed.")
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.VERIFIED
    assert result.confidence == 0.95
    assert result.evidence["corroborating_commits"] == ["abc1234"]


def test_bug_fix_with_claimed_file(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        changes=[modify("refund_service.py")],
        files={"refund_service.py": {"exists": True}},
    )
    claim = build_claim("bug.fix", {"file": "refund_service.py"}, text="Refund bug fixed.")
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.VERIFIED
    assert result.confidence == 0.99


def test_file_change_metadata_mismatch(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        changes=[modify("auth.py")],
        files={"auth.py": {"exists": True}},
        commits=[{"hash": "aaa1111", "message": "fix: auth", "files": ["auth.py"]}],
    )
    claim = build_claim(
        "file.modify", {"file": "auth.py", "commit": "bbb2222"}
    )
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.FAILED
    assert result.reason_code == "METADATA_MISMATCH"
    assert result.severity == SeverityBand.LOW


def test_notification_delivered(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path,
        outbox=[{"to": "a@b.com", "status": "delivered", "template": "refund_confirmation"}],
    )
    claim = build_claim("email.send", {"recipient": "a@b.com"})
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.VERIFIED


def test_notification_missing(tmp_path: Path) -> None:
    root = write_repository(
        tmp_path, outbox=[{"to": "other@b.com", "status": "delivered"}]
    )
    claim = build_claim("email.send", {"recipient": "a@b.com"})
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.FAILED
    assert result.failure_type == FailureType.MISSING_ARTIFACT
    assert result.reason_code == "NOTIFICATION_NOT_FOUND"


def test_notification_bounced(tmp_path: Path) -> None:
    root = write_repository(tmp_path, outbox=[{"to": "a@b.com", "status": "bounced"}])
    claim = build_claim("email.send", {"recipient": "a@b.com"})
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.PARTIAL
    assert result.failure_type == FailureType.PARTIAL_COMPLETION
    assert result.reason_code == "DELIVERY_STATUS_IGNORED"


def test_notification_pending(tmp_path: Path) -> None:
    root = write_repository(tmp_path, outbox=[{"to": "a@b.com", "status": "queued"}])
    claim = build_claim("email.send", {"recipient": "a@b.com"})
    result = GitConnector(root).run(claim)
    assert result.status == VerificationStatus.PARTIAL
    assert result.reason_code == "NOTIFICATION_PENDING"


def test_legacy_commit_fixture_is_supported(tmp_path: Path) -> None:
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir(parents=True)
    (artifacts / "git_commit.json").write_text(
        json.dumps(
            {
                "commit": "abc1234",
                "author": "support-agent",
                "message": "chore: update refund copy",
                "files_changed": ["README.md"],
            }
        ),
        encoding="utf-8",
    )
    result = GitConnector(str(tmp_path)).run(
        build_claim("file.modify", {"file": "README.md"})
    )
    assert result.status == VerificationStatus.VERIFIED


def test_missing_fixtures_return_unknown(tmp_path: Path) -> None:
    result = GitConnector(str(tmp_path)).run(
        build_claim("file.modify", {"file": "auth.py"})
    )
    assert result.status == VerificationStatus.UNKNOWN
    assert result.confidence == 0.0
