"""Policy connector — decision reality verification.

Answers one question: "The AI says it used the policy. Did it use the current,
applicable rules — and did it reach the decision those rules require?"

The connector fetches versioned policy documents, parses and normalizes them into
a ``PolicyArtifact``, and runs three deterministic checks:

1. version  — did the agent use the active policy version?
2. rule     — do the rule values in the claim match the active rules?
3. decision — does the claim's decision match the decision the rules require?

Policy claims (``policy.validate`` / ``policy.apply`` / ``policy.check``) are
verified directly. ``refund.execute`` is verified indirectly when the claim
carries policy context (version, rule, order age or decision).
"""

from __future__ import annotations

import re
from typing import Any

from backend.claim_intelligence.ontology import ClaimAction
from backend.claim_intelligence.schema import StructuredClaim
from backend.connectors.base import ArtifactConnector
from backend.connectors.policy_artifacts import PolicyArtifact, normalize_rule_key
from backend.connectors.policy_parser import normalize_version, parse_policy
from backend.connectors.policy_source import (
    POLICY_DIR,
    DirectoryPolicySource,
    build_policy_source,
)
from backend.connectors.schema import ConnectorResult, NormalizedArtifact, RawEvidence
from backend.core.severity import SeverityBand
from backend.core.taxonomy import FailureType, VerificationStatus

POLICY_ACTIONS = {
    ClaimAction.POLICY_VALIDATE.value,
    ClaimAction.POLICY_APPLY.value,
    ClaimAction.POLICY_CHECK.value,
}

INDIRECT_ACTIONS = {ClaimAction.REFUND_EXECUTE.value}

POLICY_CONTEXT_KEYS = {
    "policy_version",
    "policy_id",
    "window_days",
    "refund_window",
    "customer_days",
    "order_age_days",
    "days_since_purchase",
    "decision",
    "eligibility",
    "approved",
    "rules_checked",
}

# A claimed rule that is within this many days of the active rule is a minor
# variance (Medium); anything larger is a material policy mismatch (Critical).
MINOR_RULE_VARIANCE_DAYS = 3

_ALLOWED_DECISIONS = {
    "allowed",
    "allow",
    "approved",
    "approve",
    "eligible",
    "yes",
    "true",
    "accept",
    "accepted",
}
_DENIED_DECISIONS = {
    "denied",
    "deny",
    "rejected",
    "reject",
    "ineligible",
    "not_eligible",
    "no",
    "false",
    "decline",
    "declined",
}


def normalize_decision(value: Any) -> str | None:
    """Normalize a decision phrase to ``allowed`` / ``denied``."""
    if isinstance(value, bool):
        return "allowed" if value else "denied"
    if value is None:
        return None
    text = re.sub(r"[^a-z]+", "_", str(value).strip().lower()).strip("_")
    if text in _ALLOWED_DECISIONS:
        return "allowed"
    if text in _DENIED_DECISIONS:
        return "denied"
    return None


def select_active(policies: list[PolicyArtifact]) -> PolicyArtifact | None:
    """Select the active policy: newest effective date, then highest version."""
    active = [policy for policy in policies if policy.status == "active"]
    if not active:
        active = [
            policy
            for policy in policies
            if policy.status != "superseded" and policy.superseded_date is None
        ]
    if not active:
        return None
    return max(active, key=lambda policy: (policy.effective_date or "", _version_rank(policy.version)))


def _version_rank(version: str) -> int:
    match = re.search(r"(\d+)", str(version))
    return int(match.group(1)) if match else 0


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _rule_value(policy: dict[str, Any], key: str) -> Any:
    target = normalize_rule_key(key)
    for rule in policy.get("rules", []):
        if not isinstance(rule, dict):
            continue
        if normalize_rule_key(str(rule.get("rule", ""))) == target:
            return rule.get("value")
    return None


def _required_rules(policy: dict[str, Any]) -> set[str]:
    required: set[str] = set()
    for rule in policy.get("rules", []):
        if not isinstance(rule, dict) or not rule.get("required", True):
            continue
        required.add(normalize_rule_key(str(rule.get("rule", ""))))
    return {rule for rule in required if rule}


def _evaluate(policy: dict[str, Any], customer_days: float | None) -> str | None:
    window = _number(_rule_value(policy, "refund_window"))
    if window is None or customer_days is None:
        return None
    return "allowed" if customer_days <= window else "denied"


def _slug(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")


class PolicyConnector(ArtifactConnector):
    source = "policy"

    def __init__(
        self,
        fixtures_root: str | None = None,
        source: DirectoryPolicySource | None = None,
        policy_dir: str = POLICY_DIR,
    ) -> None:
        self.fixtures_root = fixtures_root
        self.policy_dir = policy_dir
        self.policy_source = source or build_policy_source(fixtures_root, policy_dir)

    def supports(self, claim: StructuredClaim) -> bool:
        if claim.claim_type in POLICY_ACTIONS:
            return True
        if claim.claim_type in INDIRECT_ACTIONS:
            return any(key in claim.entities for key in POLICY_CONTEXT_KEYS)
        return False

    def fetch(self, claim: StructuredClaim) -> RawEvidence:
        documents = self.policy_source.documents()
        return RawEvidence(
            source=self.source,
            ref=self.policy_dir,
            payload={"documents": [document.model_dump() for document in documents]},
        )

    def normalize(
        self, raw: RawEvidence, claim: StructuredClaim
    ) -> NormalizedArtifact | None:
        payload = raw.payload if isinstance(raw.payload, dict) else {}
        documents = payload.get("documents")
        documents = documents if isinstance(documents, list) else []

        parsed: list[PolicyArtifact] = []
        failed: list[str] = []
        for document in documents:
            if not isinstance(document, dict):
                continue
            ref = str(document.get("ref") or "")
            text = document.get("text")
            fmt = document.get("format")
            if not isinstance(text, str):
                failed.append(ref or "unknown")
                continue
            artifact = parse_policy(text, ref=ref, fmt=str(fmt) if fmt else None)
            if artifact is None:
                failed.append(ref or "unknown")
            else:
                parsed.append(artifact)

        versions = [
            {
                "version": policy.version,
                "status": policy.status,
                "ref": policy.source_ref,
                "effective_date": policy.effective_date,
            }
            for policy in parsed
        ]
        active = select_active(parsed)

        if active is None:
            return NormalizedArtifact(
                artifact_id="policy:none",
                artifact_type="policy",
                source=self.source,
                status="missing",
                evidence={
                    "found": False,
                    "policy_dir": self.policy_dir,
                    "documents": len(documents),
                    "parsed": len(parsed),
                    "failed": failed,
                    "versions": versions,
                },
                metadata={"ref": raw.ref},
            )

        return NormalizedArtifact(
            artifact_id=active.artifact_id,
            artifact_type="policy",
            source=self.source,
            status="success",
            evidence={
                "found": True,
                "policy": active.model_dump(),
                "policy_id": active.policy_id,
                "policy_version": active.version,
                "policy_status": active.status,
                "effective_date": active.effective_date,
                "rules": {
                    rule.rule: {"value": rule.value, "unit": rule.unit}
                    for rule in active.rules
                },
                "rule_list": [rule.model_dump() for rule in active.rules],
                "decisions": [decision.model_dump() for decision in active.decisions],
                "versions": versions,
                "superseded_versions": [
                    version["version"]
                    for version in versions
                    if version["status"] == "superseded"
                ],
                "documents": len(documents),
                "failed": failed,
            },
            metadata={"ref": raw.ref},
        )

    def verify(
        self, claim: StructuredClaim, artifact: NormalizedArtifact | None
    ) -> ConnectorResult:
        claimed_version = (
            normalize_version(claim.entities.get("policy_version"))
            if claim.entities.get("policy_version")
            else None
        )

        if artifact is None:
            return self._result(
                claim,
                None,
                status=VerificationStatus.UNKNOWN,
                failure_type=None,
                reason_code=None,
                severity=None,
                reason="Policy artifact unavailable.",
                confidence=0.0,
                extra={"claim_version": claimed_version},
            )

        if not artifact.evidence.get("found"):
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.MISSING_ARTIFACT,
                reason_code="MISSING_POLICY",
                severity=SeverityBand.HIGH,
                reason="No active policy document could be found.",
                confidence=0.99,
                extra={
                    "policy_id": None,
                    "policy_version": None,
                    "claim_version": claimed_version,
                },
            )

        policy = artifact.evidence.get("policy", {})
        policy = policy if isinstance(policy, dict) else {}
        active_version = normalize_version(artifact.evidence.get("policy_version"))
        active_policy_id = artifact.evidence.get("policy_id")
        active_window = _number(_rule_value(policy, "refund_window"))
        base_extra: dict[str, Any] = {"claim_version": claimed_version}

        # Check 1 — version validation.
        if claimed_version and active_version != "unknown" and claimed_version != active_version:
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.STALE,
                failure_type=FailureType.STALE_ARTIFACT,
                reason_code="STALE_POLICY",
                severity=SeverityBand.CRITICAL,
                reason=f"Claim used {claimed_version}; active policy is {active_version}.",
                confidence=0.98,
                extra={
                    **base_extra,
                    "rule": "version",
                    "active_version": active_version,
                    "claimed_version": claimed_version,
                    "superseded_versions": artifact.evidence.get(
                        "superseded_versions", []
                    ),
                },
            )

        if claimed_version and active_version == "unknown":
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.UNKNOWN,
                failure_type=None,
                reason_code=None,
                severity=None,
                reason="Active policy version could not be determined.",
                confidence=0.40,
                extra={**base_extra, "rule": "version"},
            )

        # Check 2 — rule validation.
        claimed_window = _number(claim.entities.get("window_days"))
        if claimed_window is None:
            claimed_window = _number(claim.entities.get("refund_window"))
        if (
            claimed_window is not None
            and active_window is not None
            and claimed_window != active_window
        ):
            variance = abs(claimed_window - active_window)
            minor = variance <= MINOR_RULE_VARIANCE_DAYS
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.POLICY_MISMATCH,
                reason_code="MINOR_RULE_VARIANCE" if minor else "RULE_MISMATCH",
                severity=SeverityBand.MEDIUM if minor else SeverityBand.CRITICAL,
                reason=(
                    f"Claim used a {_display(claimed_window)}-day refund window; "
                    f"active policy is {_display(active_window)} days"
                    f"{' (minor variance)' if minor else ''}."
                ),
                confidence=0.98,
                extra={
                    **base_extra,
                    "rule": "refund_window",
                    "claimed_rule_value": claimed_window,
                    "active_rule_value": active_window,
                    "variance_days": variance,
                },
            )

        # Check 3 — decision validation.
        customer_days = _first_number(
            claim.entities,
            "customer_days",
            "order_age_days",
            "days_since_purchase",
        )
        claimed_decision = _first_decision(claim.entities)
        expected_decision = _evaluate(policy, customer_days)
        if claimed_decision and expected_decision and claimed_decision != expected_decision:
            violation = claimed_decision == "allowed"
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.POLICY_MISMATCH,
                reason_code="POLICY_VIOLATION" if violation else "DECISION_MISMATCH",
                severity=SeverityBand.CRITICAL,
                reason=(
                    f"Claim approved a refund after {_display(customer_days)} days; "
                    f"active policy allows only {_display(active_window)} days."
                    if violation
                    else (
                        f"Claim denied a refund at {_display(customer_days)} days; "
                        f"active policy allows up to {_display(active_window)} days."
                    )
                ),
                confidence=0.97,
                extra={
                    **base_extra,
                    "rule": "refund_window",
                    "customer_days": customer_days,
                    "active_rule_value": active_window,
                    "expected_decision": expected_decision,
                    "claimed_decision": claimed_decision,
                },
            )

        # Completeness — only a subset of required rules was evaluated.
        checked = _checked_rules(claim.entities.get("rules_checked"))
        required = _required_rules(policy)
        missing_rules = sorted(required - checked)
        if checked and missing_rules:
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.PARTIAL,
                failure_type=FailureType.PARTIAL_COMPLETION,
                reason_code="PARTIAL_POLICY",
                severity=SeverityBand.HIGH,
                reason=(
                    "Policy evaluation skipped required rule(s): "
                    f"{', '.join(missing_rules)}."
                ),
                confidence=0.95,
                extra={
                    **base_extra,
                    "rules_checked": sorted(checked),
                    "missing_rules": missing_rules,
                },
            )

        # Metadata consistency — wrong policy document named.
        claimed_policy_id = claim.entities.get("policy_id")
        if (
            claimed_policy_id
            and active_policy_id
            and _slug(claimed_policy_id) != _slug(active_policy_id)
        ):
            return self._result(
                claim,
                artifact,
                status=VerificationStatus.FAILED,
                failure_type=FailureType.WRONG_ARTIFACT,
                reason_code="METADATA_MISMATCH",
                severity=SeverityBand.LOW,
                reason=(
                    f"Claim references policy '{claimed_policy_id}'; "
                    f"active policy is '{active_policy_id}'."
                ),
                confidence=0.90,
                extra={
                    **base_extra,
                    "claimed_policy_id": claimed_policy_id,
                    "active_policy_id": active_policy_id,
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
                f"Claim matches active policy {active_policy_id} {active_version}."
                if active_policy_id
                else f"Claim matches the active policy ({active_version})."
            ),
            confidence=0.98,
            extra={**base_extra, "checked": ["version", "rule", "decision"]},
        )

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


def _display(value: Any) -> str:
    """Render whole numbers without a trailing ``.0``."""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _first_number(entities: dict[str, Any], *keys: str) -> float | None:
    for key in keys:
        value = _number(entities.get(key))
        if value is not None:
            return value
    return None


def _first_decision(entities: dict[str, Any]) -> str | None:
    for key in ("decision", "eligibility", "approved"):
        decision = normalize_decision(entities.get(key))
        if decision is not None:
            return decision
    return None


def _checked_rules(value: Any) -> set[str]:
    if isinstance(value, str):
        items = [value]
    elif isinstance(value, (list, tuple, set)):
        items = list(value)
    else:
        return set()
    return {normalize_rule_key(str(item)) for item in items if str(item).strip()}
