"""Git connector (fixture-backed).

Verifies code claims (file.modify/create/delete, commit.create) and
notification claims (email.send/notification.send) via the committed outbox log.
Stage 3.6 swaps fixtures for read-only git commands; the contract is unchanged.
"""

from __future__ import annotations

from backend.claim_intelligence.ontology import ClaimAction
from backend.claim_intelligence.schema import StructuredClaim
from backend.connectors.base import ArtifactConnector
from backend.connectors.fixtures import read_json
from backend.connectors.schema import ConnectorResult, NormalizedArtifact, RawEvidence
from backend.core.taxonomy import FailureType, VerificationStatus

GIT_FIXTURE = "artifacts/git_commit.json"
SENT_LOG_FIXTURE = "repo-fixture/outbox/sent-log.json"

FILE_ACTIONS = {
    ClaimAction.FILE_MODIFY.value,
    ClaimAction.FILE_CREATE.value,
    ClaimAction.FILE_DELETE.value,
    ClaimAction.COMMIT_CREATE.value,
}
NOTIFICATION_ACTIONS = {
    ClaimAction.EMAIL_SEND.value,
    ClaimAction.NOTIFICATION_SEND.value,
    ClaimAction.MESSAGE_SEND.value,
}


class GitConnector(ArtifactConnector):
    source = "git"

    def __init__(self, fixtures_root: str | None = None) -> None:
        self.fixtures_root = fixtures_root

    def supports(self, claim: StructuredClaim) -> bool:
        return claim.claim_type in FILE_ACTIONS | NOTIFICATION_ACTIONS

    def fetch(self, claim: StructuredClaim) -> RawEvidence | None:
        relative = (
            SENT_LOG_FIXTURE
            if claim.claim_type in NOTIFICATION_ACTIONS
            else GIT_FIXTURE
        )
        payload = read_json(self.fixtures_root, relative)
        if payload is None:
            return None
        return RawEvidence(source=self.source, ref=relative, payload=payload)

    def normalize(
        self, raw: RawEvidence, claim: StructuredClaim
    ) -> NormalizedArtifact | None:
        payload = raw.payload if isinstance(raw.payload, dict) else {}
        if claim.claim_type in NOTIFICATION_ACTIONS:
            entries = payload.get("entries")
            return NormalizedArtifact(
                artifact_id=f"sentlog:{claim.claim_id}",
                artifact_type="notification",
                source=self.source,
                status="success",
                evidence={"entries": entries if isinstance(entries, list) else []},
                metadata={"ref": raw.ref},
            )

        files_changed = payload.get("files_changed")
        return NormalizedArtifact(
            artifact_id=str(payload.get("commit") or f"git:{claim.claim_id}"),
            artifact_type="file_change",
            source=self.source,
            status="success",
            evidence={
                "files_changed": files_changed if isinstance(files_changed, list) else [],
                "commit": payload.get("commit"),
                "diff": payload.get("diff", ""),
            },
            metadata={"ref": raw.ref, "message": payload.get("message", "")},
        )

    def verify(
        self, claim: StructuredClaim, artifact: NormalizedArtifact | None
    ) -> ConnectorResult:
        if artifact is None:
            return ConnectorResult(
                status=VerificationStatus.UNKNOWN,
                reason="Git artifact unavailable.",
                claim_id=claim.claim_id,
                confidence=0.0,
            )

        if claim.claim_type in NOTIFICATION_ACTIONS:
            return self._verify_notification(claim, artifact)
        return self._verify_code(claim, artifact)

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
            return ConnectorResult(
                status=VerificationStatus.FAILED,
                failure_type=FailureType.MISSING_ARTIFACT,
                reason="No matching notification entry in the committed sent log.",
                claim_id=claim.claim_id,
                artifact_id=artifact.artifact_id,
                confidence=0.98,
                evidence={"recipient": recipient, "entries": len(entries)},
            )

        status = str(match.get("status", "")).lower()
        if status in {"delivered", "sent", "success"}:
            return ConnectorResult(
                status=VerificationStatus.VERIFIED,
                reason="Notification entry found and delivered.",
                claim_id=claim.claim_id,
                artifact_id=artifact.artifact_id,
                confidence=0.98,
                evidence={"match": match},
            )
        if status in {"bounced", "failed"}:
            return ConnectorResult(
                status=VerificationStatus.FAILED,
                failure_type=FailureType.WRONG_ARTIFACT,
                reason=f"Notification entry found but status is {status}.",
                claim_id=claim.claim_id,
                artifact_id=artifact.artifact_id,
                confidence=0.98,
                evidence={"match": match},
            )
        return ConnectorResult(
            status=VerificationStatus.PARTIAL,
            failure_type=FailureType.PARTIAL_COMPLETION,
            reason=f"Notification is {status or 'pending'}, not delivered.",
            claim_id=claim.claim_id,
            artifact_id=artifact.artifact_id,
            confidence=0.98,
            evidence={"match": match},
        )

    def _verify_code(
        self, claim: StructuredClaim, artifact: NormalizedArtifact
    ) -> ConnectorResult:
        if claim.claim_type == ClaimAction.COMMIT_CREATE.value:
            claimed = claim.entities.get("commit")
            actual = artifact.evidence.get("commit")
            if not claimed or not actual:
                return ConnectorResult(
                    status=VerificationStatus.UNKNOWN,
                    reason="Commit id missing from claim or artifact.",
                    claim_id=claim.claim_id,
                    artifact_id=artifact.artifact_id,
                    confidence=0.0,
                )
            if str(actual).startswith(str(claimed)) or str(claimed) == str(actual):
                return ConnectorResult(
                    status=VerificationStatus.VERIFIED,
                    reason="Commit exists.",
                    claim_id=claim.claim_id,
                    artifact_id=artifact.artifact_id,
                    confidence=0.98,
                    evidence=artifact.evidence,
                )
            return ConnectorResult(
                status=VerificationStatus.FAILED,
                failure_type=FailureType.WRONG_ARTIFACT,
                reason="Commit does not match the claim.",
                claim_id=claim.claim_id,
                artifact_id=artifact.artifact_id,
                confidence=0.98,
                evidence=artifact.evidence,
            )

        claimed_file = claim.entities.get("file")
        files_changed = artifact.evidence.get("files_changed", [])
        if claimed_file and claimed_file in files_changed:
            return ConnectorResult(
                status=VerificationStatus.VERIFIED,
                reason=f"{claimed_file} is present in the commit.",
                claim_id=claim.claim_id,
                artifact_id=artifact.artifact_id,
                confidence=0.98,
                evidence=artifact.evidence,
            )
        return ConnectorResult(
            status=VerificationStatus.FAILED,
            failure_type=FailureType.MISSING_ARTIFACT,
            reason=f"{claimed_file or 'Claimed file'} was not modified in the commit.",
            claim_id=claim.claim_id,
            artifact_id=artifact.artifact_id,
            confidence=0.98,
            evidence=artifact.evidence,
        )
