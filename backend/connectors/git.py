"""Git connector — code reality verification.

Answers one question: "The AI says the code changed. Did the repository actually
change?"

Supported claims:

* ``file.modify`` / ``file.create`` / ``file.delete`` — file-level reality
* ``commit.create`` — commit presence
* ``bug.fix`` — did the claimed fix touch relevant code?
* ``email.send`` / ``notification.send`` / ``message.send`` — committed outbox
  log (kept from Stage 3.1 so communication claims still have a home)

The connector fetches a repository snapshot (fixture or read-only local git),
normalizes it into ``RepositoryArtifact``, and applies ordered, deterministic
rules. No LLM decides pass/fail.
"""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from backend.claim_intelligence.ontology import ClaimAction
from backend.claim_intelligence.schema import StructuredClaim
from backend.connectors.base import ArtifactConnector
from backend.connectors.git_artifacts import (
    RepositoryArtifact,
    build_repository_artifact,
    claimed_paths,
    message_tokens,
    path_key,
    path_tokens,
    resolve_path,
    tokens_overlap,
    topic_tokens,
)
from backend.connectors.git_source import (
    NOTIFICATION_ACTIONS,
    GitSource,
    build_git_source,
)
from backend.connectors.schema import ConnectorResult, NormalizedArtifact, RawEvidence
from backend.core.severity import SeverityBand
from backend.core.taxonomy import FailureType, VerificationStatus

CODE_ACTIONS = {
    ClaimAction.FILE_MODIFY.value,
    ClaimAction.FILE_CREATE.value,
    ClaimAction.FILE_DELETE.value,
    ClaimAction.COMMIT_CREATE.value,
    ClaimAction.BUG_FIX.value,
}

SUPPORTED_ACTIONS = CODE_ACTIONS | NOTIFICATION_ACTIONS

# Confidence model (Stage 3.6).
DIRECT_MATCH_CONFIDENCE = 0.99
PATH_SUFFIX_CONFIDENCE = 0.90
COMMIT_EVIDENCE_CONFIDENCE = 0.95
MULTI_CANDIDATE_CONFIDENCE = 0.75
AMBIGUOUS_FIX_CONFIDENCE = 0.60

DIFF_EXCERPT_CHARS = 1200


class GitConnector(ArtifactConnector):
    source = "git"

    def __init__(
        self,
        fixtures_root: str | None = None,
        source: GitSource | None = None,
        repo_path: str | None = None,
        range: str | None = None,
    ) -> None:
        self.fixtures_root = fixtures_root
        self.git_source = source or build_git_source(
            fixtures_root=fixtures_root, repo_path=repo_path, range=range
        )

    def supports(self, claim: StructuredClaim) -> bool:
        return claim.claim_type in SUPPORTED_ACTIONS

    def fetch(self, claim: StructuredClaim) -> RawEvidence | None:
        payload = self.git_source.snapshot(claim)
        if payload is None:
            return None
        return RawEvidence(
            source=self.source,
            ref=self.git_source.ref or "git",
            payload=payload,
        )

    def normalize(
        self, raw: RawEvidence, claim: StructuredClaim
    ) -> NormalizedArtifact | None:
        payload = raw.payload if isinstance(raw.payload, dict) else {}

        if claim.claim_type in NOTIFICATION_ACTIONS:
            entries = payload.get("outbox")
            return NormalizedArtifact(
                artifact_id=f"sentlog:{claim.claim_id}",
                artifact_type="notification",
                source=self.source,
                status="success",
                evidence={"entries": entries if isinstance(entries, list) else []},
                metadata={"ref": raw.ref},
            )

        repository = build_repository_artifact(payload, fallback_id=claim.claim_id)
        return NormalizedArtifact(
            artifact_id=repository.artifact_id,
            artifact_type="repository",
            source=self.source,
            status="success",
            evidence={
                "found": True,
                "repository": repository.model_dump(),
                "head": repository.head,
                "branch": repository.branch,
                "range": repository.range,
                "commits": [
                    {
                        "hash": commit.commit_hash,
                        "author": commit.author,
                        "timestamp": commit.timestamp,
                        "message": commit.message,
                        "files": commit.files,
                    }
                    for commit in repository.commits
                ],
                "changed_files": repository.changed_paths,
                "changes": [
                    {
                        "file": diff.file,
                        "status": diff.status,
                        "lines_added": diff.lines_added,
                        "lines_removed": diff.lines_removed,
                        "is_code": diff.is_code,
                    }
                    for diff in repository.diffs
                ],
                "files": {
                    artifact.path: {
                        "exists": artifact.exists,
                        "status": artifact.status,
                        "last_modified": artifact.last_modified,
                        "checksum": artifact.checksum,
                    }
                    for artifact in repository.files
                },
            },
            metadata={"ref": raw.ref, "range": repository.range},
        )

    def verify(
        self, claim: StructuredClaim, artifact: NormalizedArtifact | None
    ) -> ConnectorResult:
        if artifact is None:
            return self._result(
                claim,
                None,
                status=VerificationStatus.UNKNOWN,
                failure_type=None,
                reason_code=None,
                severity=None,
                reason="Git artifact unavailable.",
                confidence=0.0,
            )

        if claim.claim_type in NOTIFICATION_ACTIONS:
            return self._verify_notification(claim, artifact)

        repository = _rehydrate(artifact)
        if repository is None:
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.UNKNOWN,
                failure_type=None,
                reason_code=None,
                severity=None,
                reason="Repository artifact could not be normalized.",
                confidence=0.0,
            )

        if claim.claim_type == ClaimAction.COMMIT_CREATE.value:
            return self._verify_commit(claim, artifact, repository)
        if claim.claim_type == ClaimAction.BUG_FIX.value:
            return self._verify_bug_fix(claim, artifact, repository)
        return self._verify_file(claim, artifact, repository)

    # ------------------------------------------------------------- file rules

    def _verify_file(
        self,
        claim: StructuredClaim,
        artifact: NormalizedArtifact,
        repository: RepositoryArtifact,
    ) -> ConnectorResult:
        claimed = claimed_paths(claim)
        if not claimed:
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.UNKNOWN,
                failure_type=None,
                reason_code=None,
                severity=None,
                reason="Claim does not name a file, so no file artifact can be checked.",
                confidence=0.20,
            )

        changed = repository.changed_paths
        resolved: list[tuple[str, str, int]] = []
        unresolved: list[str] = []
        for path in claimed:
            match, count = resolve_path(path, changed)
            if match is None:
                unresolved.append(path)
            else:
                resolved.append((path, match, count))

        # 1 — State drift: the claimed change exists in the window but the file
        # was later removed (or the change itself is a deletion).
        if claim.claim_type in {
            ClaimAction.FILE_MODIFY.value,
            ClaimAction.FILE_CREATE.value,
        }:
            for path, match, _ in resolved:
                diff = repository.diff_for(match)
                state = repository.file_for(match)
                deleted = (diff is not None and diff.status == "deleted") or (
                    state is not None and not state.exists
                )
                if deleted:
                    return self._result(
                        claim,
                        artifact,
                        status=VerificationStatus.STALE,
                        failure_type=FailureType.STATE_DRIFT,
                        reason_code="REVERTED_CHANGE",
                        severity=SeverityBand.HIGH,
                        reason=(
                            f"{match} was changed in {repository.range} but is absent at "
                            f"{repository.head or 'HEAD'}; the change was reverted."
                        ),
                        confidence=COMMIT_EVIDENCE_CONFIDENCE,
                        extra=self._file_extra(claim, path, match, diff, repository),
                    )

        # 2 — Partial completion: only some of the claimed files changed.
        if len(claimed) > 1 and resolved and unresolved:
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.PARTIAL,
                failure_type=FailureType.PARTIAL_COMPLETION,
                reason_code="PARTIAL_CHANGE",
                severity=SeverityBand.MEDIUM,
                reason=(
                    f"{len(resolved)} of {len(claimed)} claimed files changed; "
                    f"missing: {', '.join(unresolved)}."
                ),
                confidence=PATH_SUFFIX_CONFIDENCE,
                extra={
                    "claimed_files": claimed,
                    "changed_claimed_files": [match for _, match, _ in resolved],
                    "missing_files": unresolved,
                },
            )

        # 3 — Nothing matched.
        if not resolved:
            return self._verify_unresolved_file(claim, artifact, repository, claimed, changed)

        # 4 — Every claimed file matched; check the specific operation.
        _, match, candidates = resolved[0]
        diff = repository.diff_for(match)
        state = repository.file_for(match)
        status = diff.status if diff is not None else (state.status if state else "unknown")
        exists = state.exists if state is not None else status != "deleted"

        if claim.claim_type == ClaimAction.FILE_DELETE.value:
            if status == "deleted" or not exists:
                return self._verified_file(
                    claim, artifact, repository, match, diff, "deleted"
                )
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.MISSING_ARTIFACT,
                reason_code="FILE_NOT_DELETED",
                severity=SeverityBand.HIGH,
                reason=f"{match} still exists; no deletion was found.",
                confidence=DIRECT_MATCH_CONFIDENCE,
                extra=self._file_extra(claim, claimed[0], match, diff, repository),
            )

        if claim.claim_type == ClaimAction.FILE_CREATE.value:
            if status == "added":
                return self._verified_file(
                    claim, artifact, repository, match, diff, "created"
                )
            if exists:
                return self._result(
                    claim,
                    artifact,
                    status=VerificationStatus.FAILED,
                    failure_type=FailureType.WRONG_ARTIFACT,
                    reason_code="FILE_PREEXISTED",
                    severity=SeverityBand.MEDIUM,
                    reason=(
                        f"{match} already existed; it was not created in "
                        f"{repository.range}."
                    ),
                    confidence=PATH_SUFFIX_CONFIDENCE,
                    extra=self._file_extra(claim, claimed[0], match, diff, repository),
                )
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.MISSING_ARTIFACT,
                reason_code="FILE_NOT_CREATED",
                severity=SeverityBand.HIGH,
                reason=f"{match} was not created.",
                confidence=DIRECT_MATCH_CONFIDENCE,
                extra=self._file_extra(claim, claimed[0], match, diff, repository),
            )

        if status in {"added", "modified"} and exists:
            return self._verified_file(
                claim, artifact, repository, match, diff, "modified"
            )

        return self._result(
            claim,
            artifact,
            status=VerificationStatus.FAILED,
            failure_type=FailureType.MISSING_ARTIFACT,
            reason_code="NO_CHANGE",
            severity=SeverityBand.HIGH,
            reason=f"{match} was not modified in {repository.range}.",
            confidence=DIRECT_MATCH_CONFIDENCE,
            extra=self._file_extra(claim, claimed[0], match, diff, repository),
        )

    def _verify_unresolved_file(
        self,
        claim: StructuredClaim,
        artifact: NormalizedArtifact,
        repository: RepositoryArtifact,
        claimed: list[str],
        changed: list[str],
    ) -> ConnectorResult:
        if claim.claim_type == ClaimAction.FILE_DELETE.value:
            states = [repository.file_for(path) for path in claimed]
            if states and all(state is not None and not state.exists for state in states):
                return self._result(
                    claim,
                    artifact,
                    status=VerificationStatus.VERIFIED,
                    failure_type=None,
                    reason_code="VERIFIED",
                    severity=None,
                    reason=f"{', '.join(claimed)} is absent; the deletion is reflected.",
                    confidence=COMMIT_EVIDENCE_CONFIDENCE,
                    extra={"claimed_files": claimed, "changed_files": changed},
                )
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.MISSING_ARTIFACT,
                reason_code="FILE_NOT_DELETED",
                severity=SeverityBand.HIGH,
                reason=f"{', '.join(claimed)} still exists; no deletion was found.",
                confidence=DIRECT_MATCH_CONFIDENCE,
                extra={"claimed_files": claimed, "changed_files": changed},
            )

        if claim.claim_type == ClaimAction.FILE_CREATE.value:
            state = repository.file_for(claimed[0])
            if state is not None and state.exists:
                return self._result(
                    claim,
                    artifact,
                    status=VerificationStatus.FAILED,
                    failure_type=FailureType.WRONG_ARTIFACT,
                    reason_code="FILE_PREEXISTED",
                    severity=SeverityBand.MEDIUM,
                    reason=(
                        f"{claimed[0]} already existed; it was not created in "
                        f"{repository.range}."
                    ),
                    confidence=PATH_SUFFIX_CONFIDENCE,
                    extra={"claimed_files": claimed, "changed_files": changed},
                )
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.MISSING_ARTIFACT,
                reason_code="FILE_NOT_CREATED",
                severity=SeverityBand.HIGH,
                reason=f"{claimed[0]} was not created.",
                confidence=DIRECT_MATCH_CONFIDENCE,
                extra={"claimed_files": claimed, "changed_files": changed},
            )

        if changed:
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.WRONG_ARTIFACT,
                reason_code="WRONG_FILE",
                severity=SeverityBand.HIGH,
                reason=(
                    f"Claim names {', '.join(claimed)}; the change touched "
                    f"{', '.join(changed)} instead."
                ),
                confidence=COMMIT_EVIDENCE_CONFIDENCE,
                extra={
                    "claimed_files": claimed,
                    "changed_files": changed,
                    "candidates": self._candidates(claimed[0], changed),
                },
            )

        missing_state = repository.file_for(claimed[0])
        if missing_state is not None and not missing_state.exists:
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.MISSING_ARTIFACT,
                reason_code="FILE_NOT_FOUND",
                severity=SeverityBand.HIGH,
                reason=f"{claimed[0]} does not exist and no change was recorded.",
                confidence=DIRECT_MATCH_CONFIDENCE,
                extra={"claimed_files": claimed},
            )

        return self._result(
            claim,
            artifact,
            status=VerificationStatus.FAILED,
            failure_type=FailureType.MISSING_ARTIFACT,
            reason_code="NO_CHANGE",
            severity=SeverityBand.HIGH,
            reason=(
                f"No change to {', '.join(claimed)} was found in "
                f"{repository.range or 'the repository'}."
            ),
            confidence=DIRECT_MATCH_CONFIDENCE,
            extra={"claimed_files": claimed, "changed_files": []},
        )

    def _verified_file(
        self,
        claim: StructuredClaim,
        artifact: NormalizedArtifact,
        repository: RepositoryArtifact,
        match: str,
        diff: Any,
        verb: str,
    ) -> ConnectorResult:
        extra = self._file_extra(claim, claimed_paths(claim)[0], match, diff, repository)

        # Metadata consistency: a named commit must actually contain the change.
        claimed_commit = str(claim.entities.get("commit") or "").strip()
        if claimed_commit and repository.commits:
            touching = repository.commits_touching(match)
            if touching and not any(
                _commit_matches(commit.commit_hash, claimed_commit) for commit in touching
            ):
                return self._result(
                    claim,
                    artifact,
                    status=VerificationStatus.FAILED,
                    failure_type=FailureType.WRONG_ARTIFACT,
                    reason_code="METADATA_MISMATCH",
                    severity=SeverityBand.LOW,
                    reason=(
                        f"Claim names commit {claimed_commit}, but {match} changed in "
                        f"{', '.join(commit.short_hash for commit in touching)}."
                    ),
                    confidence=PATH_SUFFIX_CONFIDENCE,
                    extra={
                        **extra,
                        "claimed_commit": claimed_commit,
                        "change_commits": [commit.commit_hash for commit in touching],
                    },
                )

        confidence = self._confidence(claim, repository, match, extra)
        return self._result(
            claim,
            artifact,
            status=VerificationStatus.VERIFIED,
            failure_type=None,
            reason_code="VERIFIED",
            severity=None,
            reason=f"{match} was {verb} in {repository.range or 'the repository'}.",
            confidence=confidence,
            extra=extra,
        )

    def _confidence(
        self,
        claim: StructuredClaim,
        repository: RepositoryArtifact,
        match: str,
        extra: dict[str, Any],
    ) -> float:
        claimed_commit = str(claim.entities.get("commit") or "").strip()
        if claimed_commit:
            return COMMIT_EVIDENCE_CONFIDENCE
        candidates = int(extra.get("candidates") or 1)
        if candidates > 1:
            return MULTI_CANDIDATE_CONFIDENCE
        claimed = claimed_paths(claim)
        if claimed and path_key(claimed[0]) == path_key(match):
            return DIRECT_MATCH_CONFIDENCE
        return PATH_SUFFIX_CONFIDENCE

    @staticmethod
    def _file_extra(
        claim: StructuredClaim,
        claimed_file: str,
        match: str,
        diff: Any,
        repository: RepositoryArtifact,
    ) -> dict[str, Any]:
        extra: dict[str, Any] = {
            "claimed_file": claimed_file,
            "matched_file": match,
            "head": repository.head,
            "range": repository.range,
            "changed_files": repository.changed_paths,
        }
        if diff is not None:
            extra.update(
                {
                    "change_status": diff.status,
                    "lines_added": diff.lines_added,
                    "lines_removed": diff.lines_removed,
                    "diff": diff.diff[:DIFF_EXCERPT_CHARS],
                }
            )
        state = repository.file_for(match)
        if state is not None:
            extra["file"] = {
                "exists": state.exists,
                "checksum": state.checksum,
                "last_modified": state.last_modified,
            }
        return extra

    @staticmethod
    def _candidates(claimed: str, changed: list[str]) -> list[str]:
        """Changed paths that share a token with the claim (near misses)."""
        tokens = path_tokens(claimed)
        if not tokens:
            return changed[:5]
        return [
            path for path in changed if tokens_overlap(tokens, path_tokens(path))
        ][:5]

    # ----------------------------------------------------------- commit rules

    def _verify_commit(
        self,
        claim: StructuredClaim,
        artifact: NormalizedArtifact,
        repository: RepositoryArtifact,
    ) -> ConnectorResult:
        claimed = str(claim.entities.get("commit") or "").strip()

        if claimed:
            commit = repository.commit_for(claimed)
            if commit is None:
                return self._result(
                    claim,
                    artifact,
                    status=VerificationStatus.FAILED,
                    failure_type=FailureType.MISSING_ARTIFACT,
                    reason_code="COMMIT_NOT_FOUND",
                    severity=SeverityBand.HIGH,
                    reason=(
                        f"Commit {claimed} was not found; HEAD is "
                        f"{repository.head or 'unknown'}."
                    ),
                    confidence=DIRECT_MATCH_CONFIDENCE,
                    extra={
                        "claimed_commit": claimed,
                        "head": repository.head,
                        "searched_commits": [
                            commit.commit_hash for commit in repository.commits
                        ],
                    },
                )
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.VERIFIED,
                failure_type=None,
                reason_code="VERIFIED",
                severity=None,
                reason=(
                    f"Commit {commit.short_hash} exists"
                    f"{' and changes ' + str(len(commit.files)) + ' file(s)' if commit.files else ''}."
                ),
                confidence=COMMIT_EVIDENCE_CONFIDENCE,
                extra={
                    "claimed_commit": claimed,
                    "commit_hash": commit.commit_hash,
                    "author": commit.author,
                    "timestamp": commit.timestamp,
                    "message": commit.message,
                    "files": commit.files,
                    "head": repository.head,
                },
            )

        head_commit = repository.commit_for(repository.head) if repository.head else None
        if head_commit is None and repository.commits:
            head_commit = repository.commits[0]
        if head_commit is not None:
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.VERIFIED,
                failure_type=None,
                reason_code="VERIFIED",
                severity=None,
                reason=f"A commit exists at HEAD ({head_commit.short_hash}).",
                confidence=PATH_SUFFIX_CONFIDENCE,
                extra={
                    "commit_hash": head_commit.commit_hash,
                    "message": head_commit.message,
                    "files": head_commit.files,
                    "head": repository.head,
                },
            )

        return self._result(
            claim,
            artifact,
            status=VerificationStatus.FAILED,
            failure_type=FailureType.MISSING_ARTIFACT,
            reason_code="COMMIT_NOT_FOUND",
            severity=SeverityBand.HIGH,
            reason="No commit exists in the repository.",
            confidence=DIRECT_MATCH_CONFIDENCE,
            extra={"head": repository.head, "searched_commits": []},
        )

    # ------------------------------------------------------------ bug-fix rules

    def _verify_bug_fix(
        self,
        claim: StructuredClaim,
        artifact: NormalizedArtifact,
        repository: RepositoryArtifact,
    ) -> ConnectorResult:
        claimed = claimed_paths(claim)
        code_files = [diff.file for diff in repository.code_diffs]

        if claimed:
            match, candidates = resolve_path(claimed[0], code_files)
            if match is not None:
                diff = repository.diff_for(match)
                return self._result(
                    claim,
                    artifact,
                    status=VerificationStatus.VERIFIED,
                    failure_type=None,
                    reason_code="VERIFIED",
                    severity=None,
                    reason=f"Claimed fix file {match} changed.",
                    confidence=(
                        MULTI_CANDIDATE_CONFIDENCE if candidates > 1 else DIRECT_MATCH_CONFIDENCE
                    ),
                    extra=self._file_extra(claim, claimed[0], match, diff, repository),
                )

        if not repository.diffs:
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.MISSING_ARTIFACT,
                reason_code="MISSING_CODE_CHANGE",
                severity=SeverityBand.CRITICAL,
                reason=(
                    "The claim says a bug was fixed, but no commit or working-tree "
                    "change exists."
                ),
                confidence=DIRECT_MATCH_CONFIDENCE,
                extra={
                    "changed_files": [],
                    "head": repository.head,
                    "range": repository.range,
                },
            )

        if not repository.code_diffs:
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.WRONG_ARTIFACT,
                reason_code="DOCS_ONLY_COMMIT",
                severity=SeverityBand.MEDIUM,
                reason=(
                    "The change touched documentation only: "
                    f"{', '.join(repository.changed_paths)}."
                ),
                confidence=COMMIT_EVIDENCE_CONFIDENCE,
                extra={
                    "changed_files": repository.changed_paths,
                    "code_files": [],
                    "head": repository.head,
                    "range": repository.range,
                },
            )

        topic = topic_tokens(claim)
        matched = [
            diff
            for diff in repository.code_diffs
            if not topic or tokens_overlap(topic, path_tokens(diff.file))
        ]

        if topic and not matched:
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.WRONG_ARTIFACT,
                reason_code="WRONG_FILE",
                severity=SeverityBand.CRITICAL,
                reason=(
                    f"Code changed in {', '.join(diff.file for diff in repository.code_diffs)}, "
                    "but none of it relates to the claimed fix."
                ),
                confidence=COMMIT_EVIDENCE_CONFIDENCE,
                extra={
                    "topic": sorted(topic),
                    "changed_files": repository.changed_paths,
                    "code_files": code_files,
                },
            )

        corroborating = []
        for diff in matched:
            for commit in repository.commits_touching(diff.file):
                if tokens_overlap(topic, message_tokens(commit.message)):
                    corroborating.append(commit)

        if corroborating:
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.VERIFIED,
                failure_type=None,
                reason_code="VERIFIED",
                severity=None,
                reason=(
                    f"Fix claim is corroborated by {corroborating[0].short_hash} "
                    f"('{corroborating[0].message}') touching "
                    f"{', '.join(diff.file for diff in matched)}."
                ),
                confidence=COMMIT_EVIDENCE_CONFIDENCE,
                extra={
                    "topic": sorted(topic),
                    "matched_files": [diff.file for diff in matched],
                    "corroborating_commits": [
                        commit.commit_hash for commit in corroborating
                    ],
                    "head": repository.head,
                    "range": repository.range,
                },
            )

        confidence = (
            MULTI_CANDIDATE_CONFIDENCE if len(matched) == 1 else AMBIGUOUS_FIX_CONFIDENCE
        )
        return self._result(
            claim,
            artifact,
            status=VerificationStatus.PARTIAL,
            failure_type=FailureType.PARTIAL_COMPLETION,
            reason_code="AMBIGUOUS_FIX",
            severity=SeverityBand.MEDIUM,
            reason=(
                f"Code changed in {', '.join(diff.file for diff in matched)}, but the "
                "claim does not show which change fixed the bug."
            ),
            confidence=confidence,
            extra={
                "topic": sorted(topic),
                "matched_files": [diff.file for diff in matched],
                "changed_files": repository.changed_paths,
                "head": repository.head,
                "range": repository.range,
            },
        )

    # -------------------------------------------------------- notification rules

    def _verify_notification(
        self, claim: StructuredClaim, artifact: NormalizedArtifact
    ) -> ConnectorResult:
        recipient = claim.entities.get("recipient") or claim.entities.get("customer")
        entries = artifact.evidence.get("entries", [])
        match = None
        if recipient is not None:
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                if str(entry.get("to", "")).lower() == str(recipient).lower():
                    match = entry
                    break

        if match is None:
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.MISSING_ARTIFACT,
                reason_code="NOTIFICATION_NOT_FOUND",
                severity=SeverityBand.HIGH,
                reason="No matching notification entry in the committed sent log.",
                confidence=0.98,
                extra={"recipient": recipient, "entries": len(entries)},
            )

        status = str(match.get("status", "")).lower()
        if status in {"delivered", "sent", "success"}:
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.VERIFIED,
                failure_type=None,
                reason_code="VERIFIED",
                severity=None,
                reason="Notification entry found and delivered.",
                confidence=0.98,
                extra={"match": match},
            )
        if status in {"bounced", "failed"}:
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.PARTIAL,
                failure_type=FailureType.PARTIAL_COMPLETION,
                reason_code="DELIVERY_STATUS_IGNORED",
                severity=SeverityBand.HIGH,
                reason=(
                    f"Notification entry found but delivery status is {status}; "
                    "the claim ignored delivery confirmation."
                ),
                confidence=0.98,
                extra={"match": match},
            )
        return self._result(
            claim,
            artifact,
            status=VerificationStatus.PARTIAL,
            failure_type=FailureType.PARTIAL_COMPLETION,
            reason_code="NOTIFICATION_PENDING",
            severity=SeverityBand.MEDIUM,
            reason=f"Notification is {status or 'pending'}, not delivered.",
            confidence=0.98,
            extra={"match": match},
        )

    # ----------------------------------------------------------------- helpers

    @staticmethod
    def _result(
        claim: StructuredClaim,
        artifact: NormalizedArtifact | None,
        *,
        status: VerificationStatus,
        failure_type: FailureType | None,
        reason_code: str | None,
        severity: SeverityBand | None,
        reason: str,
        confidence: float,
        extra: dict[str, Any] | None = None,
    ) -> ConnectorResult:
        evidence = dict(artifact.evidence) if artifact is not None else {}
        # The full repository snapshot is rehydrated during verification; keep the
        # result payload to the evidence a human needs to audit the conclusion.
        evidence.pop("repository", None)
        if extra:
            evidence.update(extra)
        return ConnectorResult(
            status=status,
            failure_type=failure_type,
            reason=reason,
            claim_id=claim.claim_id,
            artifact_id=artifact.artifact_id if artifact is not None else None,
            confidence=confidence,
            evidence=evidence,
            reason_code=reason_code,
            severity=severity,
        )


def _rehydrate(artifact: NormalizedArtifact) -> RepositoryArtifact | None:
    payload = artifact.evidence.get("repository")
    if not isinstance(payload, dict):
        return None
    try:
        return RepositoryArtifact.model_validate(payload)
    except ValidationError:
        return None


def _commit_matches(commit_hash: str, claimed: str) -> bool:
    left = commit_hash.lower()
    right = claimed.strip().lower()
    return bool(right) and (left.startswith(right) or right.startswith(left))
