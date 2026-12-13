from __future__ import annotations

from typing import Any, TypedDict

from backend.app.agents.models import (
    DiagnosticsOutput,
    EvidenceRef,
    KnowledgeOutput,
    Principal,
    ResolutionOutput,
    TriageOutput,
)


class SupportGraphState(TypedDict, total=False):
    conversation_id: str
    turn_id: str
    message: str
    principal: Principal
    sanitized_message: str
    precheck_route: str
    redaction_types: tuple[str, ...]
    effective_message: str
    selected_site_ids: tuple[str, ...]
    prior_issue_message: str | None
    is_greeting: bool
    clarification_attempts: int
    prior_missing_scope: tuple[str, ...]
    prior_follow_up_question: str | None
    session_context: dict[str, Any]
    conversation_detail: dict[str, Any]
    evidence_refs: list[EvidenceRef]
    tool_results: list[dict[str, Any]]
    triage: TriageOutput
    knowledge: KnowledgeOutput
    diagnostics: DiagnosticsOutput
    resolution: ResolutionOutput
    final_response: str
    validated_action: str
    approval_id: str
    approval_status: str
    action_result: dict[str, Any]
    model_invocations: list[dict[str, Any]]
    errors: list[str]
    security_event: str
    urgent_event: str
