"""Claim extraction pipeline: trace -> structured, verification-ready claims."""

from __future__ import annotations

import hashlib
from typing import Any

from backend.claim_intelligence.classification import classify
from backend.claim_intelligence.confidence import score_confidence
from backend.claim_intelligence.detection import is_candidate
from backend.claim_intelligence.entity_extraction import extract_entities, merge_tool_entities
from backend.claim_intelligence.normalization import normalize_entities
from backend.claim_intelligence.ontology import ACTION_CATEGORY, TOOL_TO_ACTION, ClaimAction
from backend.claim_intelligence.preprocessing import preprocess_text, split_clauses
from backend.claim_intelligence.schema import ExtractionResult, RejectedClaim, StructuredClaim
from backend.claim_intelligence.validation import dedupe_claims, validate_claim

TEXT_SPAN_TYPES = {"assistant_message", "message", "output", "response"}
TOOL_SPAN_TYPES = {"tool_call", "tool"}


def _claim_id(actor: str, run_id: str, source_span: str, action: str, text: str) -> str:
    """Deterministic claim id (same input -> same id)."""
    digest = hashlib.sha1(
        f"{actor}|{run_id}|{source_span}|{action}|{text}".encode()
    ).hexdigest()
    return f"claim_{digest[:12]}"


class ClaimExtractionPipeline:
    """Deterministic 80/20 claim extraction."""

    def extract(
        self,
        trace: dict[str, Any],
        actor: str | None = None,
        run_id: str | None = None,
    ) -> ExtractionResult:
        """Extract structured claims from an agent trace."""
        resolved_actor = actor or trace.get("agent") or trace.get("actor") or "unknown"
        resolved_run = run_id or trace.get("run_id") or "run"
        timestamp = trace.get("timestamp")
        spans = trace.get("spans") or []
        span_order = {
            str(span.get("id", f"span-{index}")): index for index, span in enumerate(spans)
        }
        contexts = self._tool_contexts(spans)

        grouped: dict[tuple[str, ClaimAction], list[dict[str, Any]]] = {}
        for index, span in enumerate(spans):
            span_type = str(span.get("type", "")).lower()
            if span_type not in TEXT_SPAN_TYPES:
                continue
            span_id = str(span.get("id", f"span-{index}"))
            text = span.get("text") or ""
            for sentence in preprocess_text(text):
                for clause in split_clauses(sentence):
                    if not is_candidate(clause):
                        continue
                    action = classify(clause)
                    if action is None:
                        continue
                    grouped.setdefault((span_id, action), []).append(
                        {"clause": clause, "index": index}
                    )

        claims: list[StructuredClaim] = []
        rejected: list[RejectedClaim] = []

        for (span_id, action), group in grouped.items():
            entities: dict[str, Any] = {}
            for item in group:
                for key, value in extract_entities(item["clause"]).items():
                    entities.setdefault(key, value)

            matched = self._match_contexts(action, contexts)
            entities = normalize_entities(merge_tool_entities(entities, matched))
            text = " ".join(dict.fromkeys(item["clause"] for item in group))

            claim = StructuredClaim(
                claim_id=_claim_id(resolved_actor, resolved_run, span_id, action.value, text),
                claim_type=action.value,
                category=ACTION_CATEGORY[action],
                actor=resolved_actor,
                timestamp=timestamp,
                status="success",
                confidence=score_confidence(bool(matched)),
                entities=entities,
                evidence=[
                    f"{span_id}: {item['clause']}" for item in group
                ]
                + [f"{ctx['span_id']}: tool {ctx['tool']}" for ctx in matched],
                source_span=span_id,
                text=text,
            )

            is_valid, reason = validate_claim(claim)
            if is_valid:
                claims.append(claim)
            else:
                rejected.append(
                    RejectedClaim(
                        text=text,
                        source_span=span_id,
                        reason=reason or "invalid claim",
                        action_guess=action.value,
                    )
                )

        claims = dedupe_claims(claims)
        claims.sort(key=lambda claim: (span_order.get(claim.source_span, 0), claim.claim_type))
        rejected.sort(
            key=lambda item: (span_order.get(item.source_span, 0), item.text or "")
        )

        return ExtractionResult(claims=claims, rejected=rejected)

    @staticmethod
    def _tool_contexts(spans: list[dict[str, Any]]) -> list[dict[str, Any]]:
        contexts: list[dict[str, Any]] = []
        for index, span in enumerate(spans):
            if str(span.get("type", "")).lower() not in TOOL_SPAN_TYPES:
                continue
            contexts.append(
                {
                    "span_id": str(span.get("id", f"span-{index}")),
                    "tool": span.get("tool", ""),
                    "input": span.get("input") or {},
                    "output": span.get("output") or {},
                }
            )
        return contexts

    @staticmethod
    def _match_contexts(
        action: ClaimAction, contexts: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        matched: list[dict[str, Any]] = []
        for context in contexts:
            tool = context["tool"]
            mapped = TOOL_TO_ACTION.get(tool)
            if mapped == action:
                matched.append(context)
            elif tool.startswith("policy.") and action.value.startswith("policy."):
                matched.append(context)
        return matched
