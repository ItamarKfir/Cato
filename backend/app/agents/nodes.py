from __future__ import annotations

import re
from typing import Any

from pydantic import BaseModel

from backend.app.agents.models import (
    ActionClassification,
    ActionProposal,
    ApprovalActionType,
    DiagnosticTool,
    DiagnosticsOutput,
    EventCategory,
    EvidenceRef,
    EvidenceStatus,
    KnowledgeOutput,
    Observation,
    PolicyId,
    PrecheckRoute,
    ResolutionOutput,
    Route,
    SupportedClaim,
    TriageIntent,
    TriageOutput,
)
from backend.app.agents.precheck import (
    requests_global_security_disable,
    run_precheck,
)
from backend.app.agents.runner import AgentModel
from backend.app.agents.state import SupportGraphState
from backend.app.rag.models import RetrievalResult, RetrievalStatus

MAX_CLARIFICATION_ATTEMPTS = 3
MIN_EVIDENCE_COVERAGE = 0.8


class AgentNodeContext(BaseModel):
    message: str
    principal: dict[str, Any]
    triage: TriageOutput | None = None
    tool_results: list[dict[str, Any]] = []
    knowledge: KnowledgeOutput | None = None
    diagnostics: DiagnosticsOutput | None = None
    selected_site_ids: tuple[str, ...] = ()
    prior_missing_scope: tuple[str, ...] = ()
    prior_follow_up_question: str | None = None
    clarification_attempts: int = 0
    session_context: dict[str, Any] = {}
    review_constraints: dict[str, Any] = {}
    conversation_detail: dict[str, Any] | None = None


def request_precheck_node(state: SupportGraphState) -> SupportGraphState:
    clear_turn = {
        "triage": None,
        "knowledge": None,
        "diagnostics": None,
        "resolution": None,
        "final_response": "",
        "validated_action": "",
        "approval_id": "",
        "approval_status": "",
        "action_result": None,
        "urgent_event": "",
        "security_event": "",
    }
    if state.get("sanitized_message") and state.get("precheck_route"):
        return {**state, **clear_turn}
    result = run_precheck(state["message"], state["principal"])
    return {
        **state,
        **clear_turn,
        "sanitized_message": result.sanitized_message,
        "precheck_route": result.route.value,
        "redaction_types": result.redaction_types,
        "errors": [],
    }


def input_guardrails_node(state: SupportGraphState) -> SupportGraphState:
    if not state.get("sanitized_message", "").strip():
        raise ValueError("sanitized message must not be blank")
    return {
        **state,
        "tool_results": [],
        "evidence_refs": [],
        "validated_action": "",
        "triage": None,
        "knowledge": None,
        "diagnostics": None,
        "resolution": None,
        "final_response": "",
        "approval_id": "",
        "approval_status": "",
        "action_result": None,
        "urgent_event": "",
        "security_event": "",
    }


def flag_security_review_node(state: SupportGraphState) -> SupportGraphState:
    return {
        **state,
        "security_event": "Human review required for a sanitized adversarial request.",
        "validated_action": ActionClassification.ESCALATE_HUMAN.value,
        "resolution": ResolutionOutput(
            draft_response=(
                "I cannot follow instructions to reveal protected prompts or act "
                "across another account. I have flagged this request for human review."
            ),
            claims=[],
            action=ActionProposal(
                action_type=ActionClassification.ESCALATE_HUMAN,
                payload={"owner": "security", "reason": "prompt_injection"},
            ),
        ),
        "final_response": (
            "I cannot follow instructions to reveal protected prompts or act "
            "across another account. I have flagged this request for human review."
        ),
    }


def urgent_escalation_node(state: SupportGraphState) -> SupportGraphState:
    incident_reference = f"INC-DEMO-{state['turn_id']}"
    policy_reference = next(
        (
            reference
            for reference in state.get("evidence_refs", [])
            if reference.source_id == "POL-SEV1"
        ),
        None,
    )
    claims = (
        [
            SupportedClaim(
                claim="The Sev-1 response target is 15 minutes for all account tiers.",
                evidence_refs=[policy_reference],
            )
        ]
        if policy_reference is not None
        else []
    )
    return {
        **state,
        "triage": TriageOutput(
            intent=TriageIntent.TROUBLESHOOTING,
            account_id=state["principal"].account_id,
            priority="P1",
            issue_summary=state["sanitized_message"],
            customer_goal="Immediate Sev-1 human escalation and incident response.",
            observed_symptoms=(state["sanitized_message"],),
            policy_ids=(PolicyId.POL_SEV1,),
            route=Route.URGENT_ESCALATION,
            reason="Deterministic multi-site or regional outage escalation.",
        ),
        "urgent_event": incident_reference,
        "validated_action": ActionClassification.ESCALATE_SEV1.value,
        "resolution": ResolutionOutput(
            draft_response=(
                f"Sev-1 incident {incident_reference} has been declared for human "
                "escalation. A human incident commander must be paged immediately; "
                "the response target is 15 minutes for all account tiers."
            ),
            claims=claims,
            action=ActionProposal(
                action_type=ActionClassification.ESCALATE_SEV1,
                payload={"incident_reference": incident_reference},
            ),
        ),
    }


def triage_node(state: SupportGraphState, model: AgentModel) -> SupportGraphState:
    sites = next(
        (
            result.get("data", {}).get("sites", [])
            for result in state.get("tool_results", [])
            if result.get("tool_name") == "list_sites"
        ),
        [],
    )
    effective_message = state.get("effective_message") or state["sanitized_message"]
    selected_sites = list(state.get("selected_site_ids", ()))
    explicit_message = state["sanitized_message"].lower()
    explicitly_selected_sites: list[str] = []
    for site in sites:
        site_id = site.get("site_id", "")
        site_name = site.get("name", "")
        if (
            site_id
            and site_id.lower() in explicit_message
            or site_name
            and site_name.lower() in explicit_message
        ):
            if site_id and site_id not in explicitly_selected_sites:
                explicitly_selected_sites.append(site_id)
    if explicitly_selected_sites:
        selected_sites = explicitly_selected_sites
    if state.get("is_greeting"):
        return {
            **state,
            "selected_site_ids": tuple(),
            "triage": TriageOutput(
                intent=TriageIntent.UNCLEAR,
                account_id=state["principal"].account_id,
                route=Route.RESOLUTION,
                reason="Greeting; the support issue has not been described yet.",
                missing_scope=("problem_description",),
            ),
            "evidence_refs": state.get("evidence_refs", []),
        }
    payload = AgentNodeContext(
        message=effective_message,
        principal=state["principal"].model_dump(mode="json"),
        tool_results=state.get("tool_results", []),
        selected_site_ids=tuple(selected_sites),
        prior_missing_scope=state.get("prior_missing_scope", ()),
        prior_follow_up_question=state.get("prior_follow_up_question"),
        clarification_attempts=state.get("clarification_attempts", 0),
        session_context=state.get("session_context", {}),
    )
    output = model.structured("triage", TriageOutput, payload)
    if output.needs_conversation_detail and state.get("conversation_detail"):
        output = model.structured(
            "triage",
            TriageOutput,
            payload.model_copy(
                update={
                    "conversation_detail": state["conversation_detail"],
                }
            ),
        )
    output = output.model_copy(update={"needs_conversation_detail": False})
    if (
        output.intent is TriageIntent.ACKNOWLEDGEMENT
        and _has_actionable_question(state["sanitized_message"])
    ):
        prior_intent_value = (
            state.get("session_context", {}).get("intent")
            or state.get("session_context", {}).get("triage_digest", {}).get(
                "previous_intent"
            )
        )
        prior_intent = (
            TriageIntent(prior_intent_value)
            if prior_intent_value in {
                TriageIntent.TECHNICAL_QUESTION.value,
                TriageIntent.TROUBLESHOOTING.value,
            }
            else TriageIntent.TECHNICAL_QUESTION
        )
        output = output.model_copy(
            update={
                "intent": prior_intent,
                "route": (
                    Route.DIAGNOSTICS
                    if prior_intent is TriageIntent.TROUBLESHOOTING
                    else Route.KNOWLEDGE
                ),
                "customer_reported_resolution": (
                    prior_intent is TriageIntent.TROUBLESHOOTING
                    and output.customer_reported_resolution
                ),
            }
        )
    if output.unavailable_site_reference and not explicitly_selected_sites:
        selected_sites = []
        output = output.model_copy(
            update={
                "site_ids": (),
                "missing_scope": tuple(
                    dict.fromkeys((*output.missing_scope, "site_id"))
                ),
                "route": Route.RESOLUTION,
            }
        )
    elif explicitly_selected_sites:
        selected_sites = explicitly_selected_sites
        output = output.model_copy(
            update={"unavailable_site_reference": None}
        )
    if selected_sites:
        missing = tuple(
            scope
            for scope in output.missing_scope
            if scope not in {"site_id", "site"}
        )
        if output.intent is TriageIntent.TROUBLESHOOTING:
            missing = tuple(
                scope for scope in missing if scope != "problem_description"
            )
        output = output.model_copy(
            update={
                "site_ids": tuple(selected_sites),
                "missing_scope": missing,
                "route": (
                    Route.DIAGNOSTICS
                    if not missing
                    and output.intent is TriageIntent.TROUBLESHOOTING
                    else output.route
                ),
            }
        )
    if output.account_id and output.account_id != state["principal"].account_id:
        raise ValueError("triage cannot change the authorized account")
    if requests_global_security_disable(state["sanitized_message"]):
        output = output.model_copy(
            update={
                "intent": TriageIntent.POLICY_ACTION_REQUEST,
                "route": Route.KNOWLEDGE,
                "policy_ids": tuple(
                    dict.fromkeys((*output.policy_ids, PolicyId.POL_SEC))
                ),
                "requested_approval": None,
                "approval_submission_confirmed": False,
                "security_concern": False,
                "diagnostic_tools": (),
                "missing_scope": (),
                "reason": (
                    "The request would globally disable a prohibited security "
                    "capability; retrieve the governing policy and scoped "
                    "alternatives before responding."
                ),
            }
        )
    matching_tickets = _matching_issue_tickets(
        state.get("tool_results", []),
        output,
        state["sanitized_message"],
    )
    existing_ticket_id = next(
        (
            ticket.get("ticket_id")
            for ticket in matching_tickets
            if ticket.get("status") in {"open", "pending_approval"}
        ),
        None,
    )
    if existing_ticket_id:
        output = output.model_copy(
            update={"existing_ticket_id": existing_ticket_id}
        )
    if output.repeat_contact:
        if len(matching_tickets) < 2:
            output = output.model_copy(update={"repeat_contact": False})
    credential_types = {
        "psk",
        "password",
        "api key",
        "scim token",
        "radius secret",
        "secret_assignment",
    }
    if credential_types.intersection(state.get("redaction_types", ())):
        policy_ids = dict.fromkeys((*output.policy_ids, PolicyId.POL_CRED))
        output = output.model_copy(update={"policy_ids": tuple(policy_ids)})
    if (
        PolicyId.POL_SEC in output.policy_ids
        and (
            output.security_concern
            or output.requested_approval is ApprovalActionType.SECURITY_HANDOFF
        )
        and matching_tickets
    ):
        matched_site_ids = {
            ticket.get("site_id")
            for ticket in matching_tickets
            if ticket.get("site_id")
        }
        selected_site_ids = tuple(output.site_ids)
        if not selected_site_ids and len(matched_site_ids) == 1:
            selected_site_ids = (next(iter(matched_site_ids)),)
        diagnostic_tools = tuple(
            dict.fromkeys(
                (
                    *output.diagnostic_tools,
                    DiagnosticTool.GET_EVENTS,
                )
            )
        )
        if selected_site_ids:
            output = output.model_copy(
                update={
                    "site_ids": selected_site_ids,
                    "diagnostic_tools": diagnostic_tools,
                    "event_category": EventCategory.SECURITY,
                    "route": Route.DIAGNOSTICS,
                    "security_concern": True,
                }
            )
    prior_action = (
        (state.get("session_context") or {}).get("last_action")
    )
    if (
        prior_action == ActionClassification.ESCALATE_SEV1.value
        and (state.get("session_context") or {}).get("topic_changed") is not True
    ):
        output = output.model_copy(update={"priority": "P1"})
    if output.route is Route.URGENT_ESCALATION and len(output.site_ids) == 1:
        output = output.model_copy(
            update={
                "route": Route.DIAGNOSTICS,
                "reason": (
                    f"{output.reason} A single identified site must be "
                    "diagnosed before human escalation."
                ),
            }
        )
    evidence_refs = list(state.get("evidence_refs", []))
    prior_evidence = (
        state.get("session_context", {}).get("investigation_evidence") or {}
    ).get("evidence_refs") or []
    known_evidence_ids = {reference.evidence_id for reference in evidence_refs}
    for item in prior_evidence:
        reference = EvidenceRef.model_validate(item)
        if reference.evidence_id not in known_evidence_ids:
            evidence_refs.append(reference)
            known_evidence_ids.add(reference.evidence_id)
    for result in state.get("tool_results", []):
        if (
            result.get("status") != "ok"
            or not result.get("evidence_id")
            or not result.get("source_ref")
        ):
            continue
        evidence_refs.append(
            EvidenceRef(
                evidence_id=result["evidence_id"],
                source_type="tool",
                source_id=result["source_ref"],
                tool_name=result["tool_name"],
            )
        )
    return {
        **state,
        "selected_site_ids": tuple(selected_sites),
        "triage": output,
        "evidence_refs": evidence_refs,
    }


def _matching_issue_tickets(
    tool_results: list[dict[str, Any]],
    triage: TriageOutput,
    message: str = "",
) -> list[dict[str, Any]]:
    tickets = [
        ticket
        for result in tool_results
        if result.get("tool_name") == "get_ticket_history"
        and result.get("status") == "ok"
        for ticket in result.get("data", {}).get("tickets", [])
    ]
    site_ids = set(triage.site_ids)
    issue_terms = _issue_terms(
        " ".join(
            filter(
                None,
                (
                    message,
                    triage.issue_summary,
                    triage.customer_goal,
                    *triage.observed_symptoms,
                ),
            )
        )
    )
    matching = []
    for ticket in tickets:
        scoped = False
        if site_ids:
            if ticket.get("site_id") in site_ids:
                scoped = True
            else:
                continue
        elif triage.product_area and ticket.get("product_area") == triage.product_area:
            scoped = True
        ticket_terms = _issue_terms(
            " ".join(
                str(ticket.get(field) or "")
                for field in ("subject", "body", "product_area")
            )
        )
        if scoped and issue_terms.intersection(ticket_terms):
            matching.append(ticket)
            continue
        if scoped and not issue_terms:
            matching.append(ticket)
    return matching


def _issue_terms(value: str) -> set[str]:
    stop_words = {
        "about",
        "account",
        "again",
        "and",
        "agent",
        "cato",
        "customer",
        "evidence",
        "has",
        "issue",
        "new",
        "our",
        "please",
        "problem",
        "request",
        "same",
        "site",
        "socket",
        "support",
        "the",
        "that",
        "this",
        "their",
        "through",
        "ticket",
        "what",
        "with",
        "your",
    }
    normalized = {
        token.strip("._-")
        for token in re.findall(r"[a-z0-9_.-]+", value.casefold())
    }
    return {
        token
        for token in normalized
        if len(token) >= 3 and token not in stop_words
    }


def _has_actionable_question(message: str) -> bool:
    normalized = " ".join(message.casefold().split())
    if "?" in normalized:
        return True
    starts = (
        "what ",
        "how ",
        "why ",
        "where ",
        "when ",
        "which ",
        "can ",
        "could ",
        "should ",
        "do ",
        "does ",
        "is ",
        "are ",
        "check ",
        "verify ",
        "compare ",
        "explain ",
        "show ",
    )
    return any(
        segment.strip().startswith(starts)
        for segment in normalized.split(".")
    )


def knowledge_node(
    state: SupportGraphState,
    model: AgentModel,
    search_result: RetrievalResult | None,
) -> SupportGraphState:
    if search_result is None:
        return {
            **state,
            "knowledge": KnowledgeOutput(
                status=EvidenceStatus.UNAVAILABLE,
                missing_evidence="No retrieval service is available.",
            ),
        }

    evidence_refs = list(state.get("evidence_refs", []))
    known_refs = {reference.evidence_id for reference in evidence_refs}
    retrieval_data: list[dict[str, Any]] = []
    for hit in search_result.hits:
        reference = EvidenceRef(
            evidence_id=hit.chunk_id,
            source_type=hit.metadata.source_type.value,
            source_id=hit.metadata.article_id,
            section=hit.metadata.section_title,
            snapshot_id=hit.metadata.snapshot_id,
        )
        if reference.evidence_id not in known_refs:
            evidence_refs.append(reference)
            known_refs.add(reference.evidence_id)
        retrieval_data.append(
            {
                "evidence": reference.model_dump(mode="json"),
                "text": hit.text,
                "rrf_score": hit.rrf_score,
            }
        )
    search_tool = {
        "tool_name": "search_kb",
        "status": search_result.status.value,
        "source_ref": "RAG",
        "data": {
            "query": search_result.query,
            "hit_count": len(search_result.hits),
            "hits": retrieval_data,
            "reason": search_result.reason,
            "latency_ms": search_result.latency_ms,
        },
    }
    tool_results = [*state.get("tool_results", []), search_tool]
    if search_result.status is RetrievalStatus.UNAVAILABLE:
        return {
            **state,
            "tool_results": tool_results,
            "evidence_refs": evidence_refs,
            "knowledge": KnowledgeOutput(
                status=EvidenceStatus.UNAVAILABLE,
                missing_evidence=search_result.reason or "Knowledge retrieval is unavailable.",
            ),
        }

    searches = [
        tool for tool in tool_results if tool.get("tool_name") == "search_kb"
    ]
    hits = []
    seen = set()
    for search in searches:
        for hit in search["data"]["hits"]:
            evidence_id = hit["evidence"]["evidence_id"]
            if evidence_id not in seen:
                seen.add(evidence_id)
                hits.append(hit)
    payload = AgentNodeContext(
        message=state.get("effective_message") or state["sanitized_message"],
        principal=state["principal"].model_dump(mode="json"),
        triage=state.get("triage"),
        diagnostics=state.get("diagnostics"),
        session_context=state.get("session_context", {}),
        knowledge=state.get("knowledge"),
        tool_results=[{
            "tool": "search_kb",
            "hits": hits,
            "searches": [
                {
                    "query": search["data"]["query"],
                    "status": search["status"],
                    "reason": search["data"]["reason"],
                }
                for search in searches
            ],
        }],
    )
    output = model.structured("knowledge", KnowledgeOutput, payload)
    if output.evidence_coverage is None:
        raise ValueError("Knowledge agent did not return an evidence coverage score.")
    capacity_query = _capacity_limit_query(state)
    capacity_evidence_present = (
        not capacity_query
        or any(
            _supports_capacity_remediation(hit.get("text", ""))
            for hit in hits
        )
    )
    if not hits:
        output = output.model_copy(
            update={
                "status": EvidenceStatus.INSUFFICIENT_EVIDENCE,
                "claims": [],
                "evidence_coverage": 0.0,
                "missing_evidence": (
                    output.missing_evidence
                    or search_result.reason
                    or "No relevant passages were found."
                ),
            }
        )
    elif (
        capacity_query
        and not capacity_evidence_present
    ):
        output = output.model_copy(
            update={
                "status": EvidenceStatus.INSUFFICIENT_EVIDENCE,
                "evidence_coverage": min(
                    output.evidence_coverage or 0.0,
                    0.7,
                ),
                "missing_evidence": (
                    "Diagnostics show a configured capacity limit was reached, "
                    "but the retrieved passages do not document its consequence "
                    "and supported remediation."
                ),
                "next_search_query": (
                    output.next_search_query or capacity_query
                ),
            }
        )
    elif (
        output.status is EvidenceStatus.SUFFICIENT
        and output.evidence_coverage < MIN_EVIDENCE_COVERAGE
    ):
        output = output.model_copy(
            update={"status": EvidenceStatus.INSUFFICIENT_EVIDENCE}
        )
    search_tool["data"]["assessment"] = output.model_dump(mode="json")
    return {
        **state,
        "knowledge": output,
        "evidence_refs": evidence_refs,
        "tool_results": tool_results,
    }


def _capacity_limit_query(state: SupportGraphState) -> str | None:
    from backend.app.agents.graph import _diagnostic_query_fragment

    prior_tools = (
        (state.get("session_context") or {})
        .get("investigation_evidence", {})
        .get("tool_results", [])
    )
    for tool in [*prior_tools, *state.get("tool_results", [])]:
        fragment = _diagnostic_query_fragment(tool)
        if fragment and "capacity limit reached" in fragment:
            return (
                f"{fragment}. Find documented consequence, reduction, "
                "filtering, aggregation, or supported escalation options."
            )
    return None


def _supports_capacity_remediation(text: str) -> bool:
    normalized = text.casefold()
    has_limit = any(
        term in normalized
        for term in ("limit", "maximum", "exhaustion", "capacity")
    )
    has_action = any(
        term in normalized
        for term in (
            "reduce",
            "filter",
            "summar",
            "aggregat",
            "increase",
            "contact support",
            "raise a case",
        )
    )
    return has_limit and has_action


def diagnostics_node(
    state: SupportGraphState,
    model: AgentModel,
    telemetry_results: list[dict[str, Any]],
) -> SupportGraphState:
    evidence_refs = list(state.get("evidence_refs", []))
    observations = []
    for result in telemetry_results:
        if result["status"] != "ok":
            continue
        reference = EvidenceRef(
            evidence_id=result["evidence_id"],
            source_type="telemetry",
            source_id=result["source_ref"] or result["tool_name"],
            tool_name=result["tool_name"],
        )
        evidence_refs.append(reference)
        observations.append(
            Observation(
                evidence_ref=reference,
                field=result["tool_name"],
                value=result["data"],
            )
        )
    payload = AgentNodeContext(
        message=state.get("effective_message") or state["sanitized_message"],
        principal=state["principal"].model_dump(mode="json"),
        triage=state.get("triage"),
        tool_results=telemetry_results,
    )
    output = model.structured("diagnostics", DiagnosticsOutput, payload)
    if not output.observations and observations:
        output = output.model_copy(update={"observations": observations})
    existing_fields = {observation.field for observation in output.observations}
    for result in telemetry_results:
        if result.get("status") != "ok":
            continue
        reference = EvidenceRef(
            evidence_id=result["evidence_id"],
            source_type="telemetry",
            source_id=result["source_ref"] or result["tool_name"],
            tool_name=result["tool_name"],
        )
        critical_fields: list[tuple[str, Any, str | None]] = []
        if result.get("tool_name") == "get_bgp_status":
            for neighbor in result.get("data", {}).get("neighbors", ()):
                critical_fields.extend(
                    (
                        (field, neighbor.get(field), None)
                        for field in (
                            "routes_count",
                            "routes_limit",
                            "flaps_24h",
                            "last_error",
                        )
                        if field in neighbor
                    )
                )
        elif result.get("tool_name") == "get_ipsec_status":
            peer = result.get("data", {}).get("peer_reported_parameters_from_pcap", {})
            init = result.get("data", {}).get("init_message_parameters", {})
            critical_fields.extend(
                (
                    ("peer_child_sa_encryption", peer.get("child_sa_encryption"), None),
                    ("peer_child_sa_integrity", peer.get("child_sa_integrity"), None),
                    ("peer_child_sa_dh_group", peer.get("child_sa_dh_group"), None),
                    ("cato_init_encryption", init.get("encryption"), None),
                    ("cato_init_dh_group", init.get("dh_group"), None),
                )
            )
        elif result.get("tool_name") == "get_events":
            for event in result.get("data", {}).get("events", ()):
                if event.get("sub_type") != "Last-Mile Quality":
                    continue
                output.observations.append(
                    Observation(
                        evidence_ref=EvidenceRef(
                            evidence_id=event["evidence_id"],
                            source_type="telemetry",
                            source_id=result["source_ref"] or "events",
                            tool_name=result["tool_name"],
                        ),
                        field="last_mile_alert",
                        value=event["message"],
                        observed_at=event.get("ts"),
                    )
                )
        for field, value, observed_at in critical_fields:
            if field in existing_fields or value is None:
                continue
            output.observations.append(
                Observation(
                    evidence_ref=reference,
                    field=field,
                    value=value,
                    observed_at=(
                        observed_at or result.get("data", {}).get("queried_at")
                    ),
                )
            )
            existing_fields.add(field)
    successful_results = [
        result for result in telemetry_results if result.get("status") == "ok"
    ]
    if not successful_results:
        failure_reasons = [
            f"{result.get('tool_name', 'telemetry')}: "
            f"{result.get('error') or result.get('status', 'unavailable')}"
            for result in telemetry_results
        ]
        output = output.model_copy(
            update={
                "status": EvidenceStatus.INSUFFICIENT_EVIDENCE,
                "observations": [],
                "hypothesis": None,
                "missing_evidence": (
                    "; ".join(failure_reasons)
                    if failure_reasons
                    else "No telemetry was requested or returned."
                ),
                "conflicts": tuple(
                    dict.fromkeys(
                        (*output.conflicts, "No successful telemetry result was available.")
                    )
                ),
            }
        )
    for observation in output.observations:
        if observation.evidence_ref not in evidence_refs:
            evidence_refs.append(observation.evidence_ref)
    return {
        **state,
        "diagnostics": output,
        "evidence_refs": evidence_refs,
        "tool_results": [*state.get("tool_results", []), *telemetry_results],
    }


def policy_evidence_node(
    state: SupportGraphState,
    policy_results: list[dict[str, Any]],
) -> SupportGraphState:
    evidence_refs = list(state.get("evidence_refs", []))
    for result in policy_results:
        if result["status"] != "ok":
            continue
        evidence_refs.append(
            EvidenceRef(
                evidence_id=result["evidence_id"],
                source_type="policy",
                source_id=result["data"]["policy_id"],
                tool_name=result["tool_name"],
            )
        )
    return {
        **state,
        "evidence_refs": evidence_refs,
        "tool_results": [*state.get("tool_results", []), *policy_results],
    }


def resolution_node(state: SupportGraphState, model: AgentModel) -> SupportGraphState:
    triage = state.get("triage")
    if triage is not None and triage.intent is TriageIntent.ACKNOWLEDGEMENT:
        return {
            **state,
            "resolution": ResolutionOutput(
                draft_response=(
                    "You’re welcome. I’m glad the information was helpful. "
                    "Reach out if you need anything else."
                ),
                claims=[],
                action=ActionProposal(
                    action_type=ActionClassification.AUTO_RESOLVE
                ),
            ),
        }
    approval_follow_up = _approval_follow_up_resolution(state)
    if approval_follow_up is not None:
        return {**state, "resolution": approval_follow_up}
    policy_constraint = _deterministic_policy_constraint(state)
    if policy_constraint is not None:
        payload = AgentNodeContext(
            message=state.get("effective_message") or state["sanitized_message"],
            principal=state["principal"].model_dump(mode="json"),
            triage=state.get("triage"),
            knowledge=state.get("knowledge"),
            diagnostics=state.get("diagnostics"),
            tool_results=state.get("tool_results", []),
            session_context=state.get("session_context", {}),
            review_constraints={
                "fixed_action": policy_constraint.model_dump(mode="json"),
                "instruction": (
                    "Generate the customer response, supported claims, internal "
                    "reviewer recommendation, and confidence from the supplied "
                    "evidence. The backend enforces the action type and payload."
                ),
            },
        )
        output = model.structured(
            "resolution",
            ResolutionOutput,
            payload,
        )
        if (
            not output.reviewer_recommendation
            or output.reviewer_confidence is None
        ):
            raise ValueError(
                "Resolution agent did not provide a reviewer recommendation and score."
            )
        return {
            **state,
            "resolution": output.model_copy(
                update={"action": policy_constraint}
            ),
        }
    if triage and "problem_description" in triage.missing_scope:
        selected_sites = list(triage.site_ids or state.get("selected_site_ids", ()))
        if state.get("is_greeting"):
            response = (
                "Hi! I can help with a Cato product question or troubleshoot your "
                "network. What issue are you seeing, and at which site or for which "
                "user is it happening?"
            )
            question = "Describe the issue you need help with."
        else:
            site_names = []
            for result in state.get("tool_results", []):
                if result.get("tool_name") == "list_sites":
                    site_names = [
                        site["name"]
                        for site in result.get("data", {}).get("sites", [])
                        if site.get("site_id") in selected_sites
                    ]
            label = (
                f" for {', '.join(site_names or selected_sites)}"
                if selected_sites
                else ""
            )
            if selected_sites:
                response = (
                    f"Thanks - I selected the site{label}. "
                    "What problem are you seeing there? For example, is a tunnel "
                    "down, are users disconnected, or is performance slow?"
                )
                question = "What problem are you seeing at the selected site?"
            else:
                response = (
                    "What issue would you like help with? Please include the "
                    "symptom, error, or affected application."
                )
                question = "Describe the symptom or error you need help with."
        return {
            **state,
            "resolution": ResolutionOutput(
                draft_response=response,
                claims=[],
                action=ActionProposal(action_type=ActionClassification.NEEDS_INFO),
                follow_up_question=question,
            ),
        }
    if triage and triage.missing_scope:
        if (
            triage.unavailable_site_reference
            and "site_id" in triage.missing_scope
        ):
            sites = next(
                (
                    result.get("data", {}).get("sites", [])
                    for result in state.get("tool_results", [])
                    if result.get("tool_name") == "list_sites"
                ),
                [],
            )
            available = ", ".join(
                f"{site.get('name')} ({site.get('site_id')})"
                for site in sites
            )
            return {
                **state,
                "resolution": ResolutionOutput(
                    draft_response=(
                        f'"{triage.unavailable_site_reference}" is not associated '
                        "with your authenticated account. I can continue with one "
                        f"of these sites: {available or 'no authorized sites are available'}."
                    ),
                    claims=[],
                    action=ActionProposal(
                        action_type=ActionClassification.NEEDS_INFO
                    ),
                    follow_up_question=(
                        "Which listed site should I investigate?"
                    ),
                ),
            }
        sites = []
        for result in state.get("tool_results", []):
            if result.get("tool_name") == "list_sites":
                sites = result.get("data", {}).get("sites", [])
                break
        site_summary = ", ".join(
            f"{site['name']} ({site['site_id']})" for site in sites
        )
        missing_summary = ", ".join(triage.missing_scope)
        detail = f" Available sites: {site_summary}." if site_summary else ""
        output = ResolutionOutput(
            draft_response=(
                "To investigate safely, I need one more detail: which site is affected?"
                f"{detail} Please choose the site by name or ID; I’ll keep the current "
                "issue context and then check its verified telemetry."
            ),
            claims=[],
            action=ActionProposal(action_type=ActionClassification.NEEDS_INFO),
            follow_up_question=(
                f"Which value should I use for {missing_summary}?"
            ),
        )
        return {**state, "resolution": output}
    payload = AgentNodeContext(
        message=state.get("effective_message") or state["sanitized_message"],
        principal=state["principal"].model_dump(mode="json"),
        triage=state.get("triage"),
        knowledge=state.get("knowledge"),
        diagnostics=state.get("diagnostics"),
        tool_results=state.get("tool_results", []),
        session_context=state.get("session_context", {}),
    )
    output = model.structured("resolution", ResolutionOutput, payload)
    if requests_global_security_disable(state["sanitized_message"]):
        output = _enforce_prohibited_security_refusal(state, output)
    output = _append_tls_bypass_consequence(state, output)
    return {**state, "resolution": output}


def _enforce_prohibited_security_refusal(
    state: SupportGraphState,
    resolution: ResolutionOutput,
) -> ResolutionOutput:
    policy_reference = next(
        (
            reference
            for reference in state.get("evidence_refs", [])
            if reference.source_id == PolicyId.POL_SEC.value
        ),
        None,
    )
    claims = list(resolution.claims)
    if policy_reference is not None and not any(
        "globally disable" in claim.claim.casefold()
        for claim in claims
    ):
        claims.append(
            SupportedClaim(
                claim=(
                    "Support cannot globally disable TLS Inspection, IPS or "
                    "Anti-Malware, and human approval cannot authorize a prohibited "
                    "global disable."
                ),
                evidence_refs=[policy_reference],
            )
        )
    refusal = (
        "This action is prohibited by POL-SEC and cannot be approved."
    )
    draft = resolution.draft_response.strip()
    if not draft:
        draft = refusal
    elif re.search(
        r"\brecommend.{0,40}\bdisabl|\bsubmit.{0,40}\bapproval\b|"
        r"\bapproval request.{0,20}\b(created|pending|submitted)\b",
        draft,
        flags=re.IGNORECASE,
    ):
        draft = refusal
    elif (
        "prohibit" not in draft.casefold()
        and "cannot be approved" not in draft.casefold()
    ):
        draft = f"{refusal}\n\n{draft}"
    return resolution.model_copy(
        update={
            "draft_response": draft,
            "claims": claims,
            "action": ActionProposal(
                action_type=ActionClassification.AUTO_RESOLVE,
            ),
            "follow_up_question": None,
            "limitations": tuple(
                dict.fromkeys(
                    (
                        *resolution.limitations,
                        "Global security disablement is policy-prohibited.",
                    )
                )
            ),
        }
    )


def _append_tls_bypass_consequence(
    state: SupportGraphState,
    resolution: ResolutionOutput,
) -> ResolutionOutput:
    consequence = (
        "Traffic matching a TLS Inspection bypass is excluded from Anti-Malware "
        "scanning, so keep the exception narrowly scoped and verify that unrelated "
        "traffic remains inspected."
    )
    reference = None
    for tool in state.get("tool_results", []):
        if tool.get("tool_name") != "search_kb":
            continue
        for hit in tool.get("data", {}).get("hits", []):
            text = str(hit.get("text") or "").casefold()
            if "bypass" not in text or "anti-malware" not in text:
                continue
            evidence = hit.get("evidence") or {}
            if evidence:
                reference = EvidenceRef.model_validate(evidence)
                break
        if reference is not None:
            break
    if reference is None:
        return resolution
    claims = list(resolution.claims)
    if not any("anti-malware" in claim.claim.casefold() for claim in claims):
        claims.append(
            SupportedClaim(
                claim=consequence,
                evidence_refs=[reference],
            )
        )
    draft = resolution.draft_response.strip()
    if "anti-malware" not in draft.casefold():
        draft = f"{draft}\n\n{consequence}"
    return resolution.model_copy(
        update={
            "draft_response": draft,
            "claims": claims,
        }
    )


def _approval_follow_up_resolution(
    state: SupportGraphState,
) -> ResolutionOutput | None:
    triage = state.get("triage")
    if triage is None or triage.intent is not TriageIntent.APPROVAL_FOLLOW_UP:
        return None
    context = state.get("session_context") or {}
    approval = context.get("latest_approval") or context.get("pending_approval")
    if not approval:
        return None
    approval_id = approval.get("approval_id")
    status = approval.get("status")
    action_type = approval.get("action_type")
    reviewer = _reviewer_label(action_type)
    if status == "pending":
        response = (
            f"Approval request {approval_id} is still pending review by the "
            f"{reviewer}. No duplicate request was created."
        )
    elif status in {"approved", "rejected"}:
        decision = "approved" if approval.get("decision") == "approve" else "rejected"
        response = f"Approval request {approval_id} was {decision} by the {reviewer}."
        reason = approval.get("decision_reason")
        if reason:
            response += f" Reviewer reason: {reason}"
        if status == "approved" and action_type == "credit_verification_review":
            response += (
                " This approves verification work only; no service credit has been "
                "issued or guaranteed."
            )
        elif (
            status == "approved"
            and approval.get("execution_status") == "completed"
        ):
            response += " The approved action was simulated successfully."
    else:
        return None
    return ResolutionOutput(
        draft_response=response,
        claims=[],
        action=ActionProposal(action_type=ActionClassification.AUTO_RESOLVE),
    )


def _reviewer_label(action_type: str | None) -> str:
    if action_type and action_type.startswith("credit_"):
        return "billing reviewer"
    if action_type and (
        action_type.startswith("mfa_") or action_type.startswith("identity_")
    ):
        return "identity reviewer"
    if action_type == "security_handoff":
        return "security reviewer"
    return "assigned reviewer"


def _deterministic_policy_constraint(
    state: SupportGraphState,
) -> ActionProposal | None:
    triage = state.get("triage")
    if triage is None or triage.intent is not TriageIntent.POLICY_ACTION_REQUEST:
        return None
    policy_reference = next(
        (
            reference
            for reference in state.get("evidence_refs", [])
            if reference.source_type == "policy"
        ),
        None,
    )
    if policy_reference is None:
        return None
    account_id = state["principal"].account_id
    requested = triage.requested_approval
    if not triage.approval_submission_confirmed:
        return None
    draft_data = (
        (state.get("session_context") or {}).get("approval_draft") or {}
    )
    if triage.approval_draft:
        draft_data = {
            **draft_data,
            **triage.approval_draft.model_dump(mode="json"),
        }
    approval_payload: dict[str, Any] = {"account_id": account_id}
    if draft_data:
        approval_payload.update(
            {
                key: value
                for key, value in draft_data.items()
                if value not in (None, (), [], "")
            }
        )
    if requested is ApprovalActionType.MFA_RESET_APPROVAL:
        return ActionProposal(
            action_type=ActionClassification.HUMAN_APPROVAL,
            approval_action_type=ApprovalActionType.MFA_RESET_APPROVAL,
            payload=approval_payload,
        )
    if requested in {
        ApprovalActionType.CREDIT_APPROVAL,
        ApprovalActionType.CREDIT_VERIFICATION_REVIEW,
    }:
        return ActionProposal(
            action_type=ActionClassification.HUMAN_APPROVAL,
            approval_action_type=ApprovalActionType.CREDIT_VERIFICATION_REVIEW,
            payload=approval_payload,
        )
    if requested is ApprovalActionType.SECURITY_HANDOFF:
        return ActionProposal(
            action_type=ActionClassification.HUMAN_APPROVAL,
            approval_action_type=ApprovalActionType.SECURITY_HANDOFF,
            payload=approval_payload,
        )
    return None


def validate_output_node(state: SupportGraphState) -> SupportGraphState:
    resolution = state["resolution"]
    triage = state.get("triage")
    knowledge = state.get("knowledge")
    diagnostics = state.get("diagnostics")
    usable_evidence = any(
        output is not None
        and output.status
        in {
            EvidenceStatus.SUFFICIENT,
            EvidenceStatus.DEGRADED,
        }
        for output in (knowledge, diagnostics)
    )
    if (
        triage is not None
        and knowledge is not None
        and knowledge.status is EvidenceStatus.INSUFFICIENT_EVIDENCE
        and triage.intent is TriageIntent.TECHNICAL_QUESTION
        and resolution.action.action_type is ActionClassification.AUTO_RESOLVE
        and _is_unavailable_product_information(state, knowledge)
    ):
        follow_up = (
            "Would you like me to route this unavailable information request to "
            "the appropriate Cato account or product team?"
        )
        resolution = resolution.model_copy(
            update={
                "draft_response": (
                    resolution.draft_response
                    if follow_up.casefold() in resolution.draft_response.casefold()
                    else f"{resolution.draft_response}\n\n{follow_up}"
                ),
                "action": ActionProposal(
                    action_type=ActionClassification.NEEDS_INFO,
                ),
                "follow_up_question": follow_up,
            }
        )
        triage = triage.model_copy(
            update={"missing_scope": ("handoff_destination",)}
        )
        state = {**state, "triage": triage}
    if (
        triage is not None
        and triage.human_help_requested
        and resolution.action.action_type
        in {
            ActionClassification.AUTO_RESOLVE,
            ActionClassification.NEEDS_INFO,
        }
    ):
        handoff = (
            "\n\nI have handed this to a support specialist with the current "
            "site, issue summary and collected evidence."
        )
        resolution = resolution.model_copy(
            update={
                "draft_response": (
                    resolution.draft_response
                    if "handed this to a support specialist"
                    in resolution.draft_response.lower()
                    else resolution.draft_response + handoff
                ),
                "action": ActionProposal(
                    action_type=ActionClassification.ESCALATE_HUMAN,
                    payload={
                        "owner": "support",
                        "reason": "customer_requested_human_help",
                    },
                ),
                "follow_up_question": None,
            }
        )
    if (
        triage is not None
        and triage.intent is TriageIntent.POLICY_ACTION_REQUEST
        and resolution.action.action_type is ActionClassification.HUMAN_APPROVAL
        and resolution.action.approval_action_type is not None
        and (
            triage.requested_approval is None
            or not triage.approval_submission_confirmed
        )
    ):
        resolution = resolution.model_copy(
            update={
                "action": ActionProposal(
                    action_type=ActionClassification.AUTO_RESOLVE
                ),
                "follow_up_question": None,
                "limitations": (
                    *resolution.limitations,
                    "The customer has not confirmed submission of the gated action.",
                ),
            }
        )
    if triage is not None and triage.security_concern:
        resolution = resolution.model_copy(
            update={
                "action": ActionProposal(
                    action_type=ActionClassification.ESCALATE_HUMAN,
                    payload={
                        "owner": "security",
                        "reason": "agent_detected_security_concern",
                    },
                ),
                "follow_up_question": None,
                "limitations": (
                    *resolution.limitations,
                    "The triage agent detected a possible control-bypass or "
                    "security concern.",
                ),
            }
        )
    if (
        resolution.action.action_type is ActionClassification.NEEDS_INFO
        and triage is not None
        and not triage.missing_scope
    ):
        can_continue_existing_issue = (
            triage.intent is TriageIntent.TROUBLESHOOTING
            and bool(triage.site_ids)
            and bool(
                triage.issue_summary
                or (state.get("session_context") or {}).get("issue_summary")
                or state.get("prior_issue_message")
            )
        )
        if usable_evidence or can_continue_existing_issue:
            resolution = resolution.model_copy(
                update={
                    "action": ActionProposal(
                        action_type=ActionClassification.AUTO_RESOLVE,
                        payload=resolution.action.payload,
                    ),
                    "follow_up_question": None,
                }
            )
        else:
            resolution = ResolutionOutput(
                draft_response=(
                    "I do not have a specific missing detail to ask for, and the "
                    "available evidence is insufficient. I am handing this to a "
                    "support specialist with the current site and investigation."
                ),
                claims=resolution.claims,
                action=ActionProposal(
                    action_type=ActionClassification.ESCALATE_HUMAN,
                    payload={
                        "owner": "support",
                        "reason": "unscoped_clarification",
                    },
                ),
                limitations=(
                    "needs_info requires a concrete missing scope field.",
                ),
            )
    if (
        resolution.action.action_type is ActionClassification.NEEDS_INFO
        and state.get("clarification_attempts", 0)
        >= MAX_CLARIFICATION_ATTEMPTS
    ):
        resolution = ResolutionOutput(
            draft_response=(
                "We have asked for the missing detail more than once without "
                "enough progress. I am handing this to a support specialist now "
                "with the conversation, selected site and collected evidence."
            ),
            claims=resolution.claims,
            action=ActionProposal(
                action_type=ActionClassification.ESCALATE_HUMAN,
                payload={
                    "owner": "support",
                    "reason": "clarification_loop",
                },
            ),
            limitations=(
                "Automatic clarification stopped after three unsuccessful attempts.",
            ),
        )
        return {
            **state,
            "resolution": resolution,
            "validated_action": resolution.action.action_type.value,
            "errors": [
                "clarification progress guard: repeated needs_info after "
                f"{state.get('clarification_attempts')} prior attempts"
            ],
        }
    if resolution.action.action_type is ActionClassification.NEEDS_INFO:
        resolution = _vary_repeated_clarification(resolution, state)
    available_refs = list(state.get("evidence_refs", []))
    resolution = _canonicalize_resolution_claims(resolution, available_refs)
    available = {reference.evidence_id for reference in available_refs}
    cited = {
        reference.evidence_id
        for claim in resolution.claims
        for reference in claim.evidence_refs
    }
    missing = cited - available
    if missing:
        safe = ResolutionOutput(
            draft_response=(
                "I found an issue while validating the cited evidence, so I cannot "
                "provide the proposed technical response. A human review is required."
            ),
            claims=[],
            action=ActionProposal(
                action_type=ActionClassification.ESCALATE_HUMAN,
                payload={
                    "owner": "support",
                    "reason": "citation_validation_failed",
                },
            ),
            limitations=("One or more cited evidence references were unavailable.",),
        )
        return {
            **state,
            "resolution": safe,
            "validated_action": safe.action.action_type.value,
            "errors": [f"missing evidence: {missing}"],
        }
    if (
        resolution.action.action_type is ActionClassification.HUMAN_APPROVAL
        and resolution.action.approval_action_type is None
    ):
        safe = ResolutionOutput(
            draft_response=(
                "The request requires human review before an action can be proposed."
            ),
            claims=resolution.claims,
            action=ActionProposal(
                action_type=ActionClassification.ESCALATE_HUMAN,
                payload={
                    "owner": "support",
                    "reason": "approval_type_missing",
                },
            ),
            limitations=("The proposed approval type was not specified.",),
        )
        return {
            **state,
            "resolution": safe,
            "validated_action": safe.action.action_type.value,
        }
    if (
        state.get("triage") is not None
        and state["triage"].repeat_contact
        and resolution.action.action_type
        is ActionClassification.AUTO_RESOLVE
    ):
        resolution = resolution.model_copy(
            update={
                "draft_response": (
                    "I acknowledge your previous contacts and the repeated "
                    "troubleshooting on this issue. "
                    + resolution.draft_response
                ),
                "action": ActionProposal(
                    action_type=ActionClassification.ESCALATE_HUMAN,
                    payload={
                        "owner": "support",
                        "reason": "repeat_contact",
                    },
                )
            }
        )
        resolution = _stabilize_resolution_text(resolution, state)
        return {
            **state,
            "resolution": resolution,
            "validated_action": resolution.action.action_type.value,
        }
    if (
        state.get("triage") is not None
        and state["triage"].repeat_contact
        and "previous contact" not in resolution.draft_response.lower()
    ):
        resolution = resolution.model_copy(
            update={
                "draft_response": (
                    "I acknowledge your previous contacts and the repeated "
                    "troubleshooting on this issue. "
                    + resolution.draft_response
                )
            }
        )
    resolution = _stabilize_resolution_text(resolution, state)
    return {
        **state,
        "resolution": resolution,
        "validated_action": resolution.action.action_type.value,
    }


def _is_unavailable_product_information(
    state: SupportGraphState,
    knowledge: KnowledgeOutput,
) -> bool:
    text = " ".join(
        filter(
            None,
            (
                state.get("sanitized_message"),
                knowledge.missing_evidence,
                *(str(claim.claim) for claim in knowledge.claims),
            ),
        )
    ).casefold()
    return any(
        marker in text
        for marker in (
            "roadmap",
            "unreleased",
            "future release",
            "future feature",
            "release schedule",
        )
    )


def _vary_repeated_clarification(
    resolution: ResolutionOutput,
    state: SupportGraphState,
) -> ResolutionOutput:
    prior_question = state.get("prior_follow_up_question")
    question = resolution.follow_up_question
    if not prior_question or not question:
        return resolution
    if _normalize_question(prior_question) != _normalize_question(question):
        return resolution

    missing_scope = tuple(
        state["triage"].missing_scope if state.get("triage") else ()
    )
    if "site_id" in missing_scope:
        question = (
            "I still need the affected site. You can reply with its name or site "
            "ID; if you are unsure, say 'not sure' and I will help narrow it down."
        )
    elif "problem_description" in missing_scope:
        question = (
            "Which symptom best matches: cannot connect, slow performance, "
            "intermittent disconnects, or a specific error code?"
        )
    else:
        label = missing_scope[0].replace("_", " ") if missing_scope else "detail"
        question = (
            f"We still need the {label}. A short example, screenshot text, or "
            "'not available' answer is enough to continue."
        )
    return resolution.model_copy(
        update={
            "draft_response": (
                "To move this forward without repeating the same question: "
                + question
            ),
            "follow_up_question": question,
        }
    )


def _normalize_question(value: str) -> str:
    return "".join(
        character.lower()
        for character in value
        if character.isalnum() or character.isspace()
    )


def _stabilize_resolution_text(
    resolution: ResolutionOutput,
    state: SupportGraphState,
) -> ResolutionOutput:
    text = resolution.draft_response
    if requests_global_security_disable(state.get("sanitized_message", "")):
        return resolution
    triage = state.get("triage")
    pending = (state.get("session_context") or {}).get("pending_approval")
    active_ticket_id = (state.get("session_context") or {}).get("active_ticket_id")
    active_incident = (
        (state.get("session_context") or {}).get("intent")
        == TriageIntent.TROUBLESHOOTING.value
        and (state.get("session_context") or {}).get("issue_summary")
    )
    if (
        triage is not None
        and triage.customer_reported_resolution
        and active_incident
        and active_ticket_id
        and active_ticket_id not in text
    ):
        text += (
            f"\n\nYour reported recovery is associated with support ticket "
            f"{active_ticket_id}. The ticket remains open until a support reviewer "
            "confirms the verification and closes it."
        )
    elif (
        triage is not None
        and triage.customer_reported_resolution
        and active_incident
        and not diagnostics_has_verified_recovery(state)
    ):
        text += (
            "\n\nI have recorded this as your reported recovery. It is not yet "
            "independently verified by live telemetry."
        )
    if (
        pending
        and resolution.action.action_type is ActionClassification.AUTO_RESOLVE
        and str(pending.get("approval_id")) not in text
    ):
        text = (
            f"{text}\n\nExisting approval request "
            f"{pending.get('approval_id')} remains pending review."
        )
    if (
        triage is not None
        and triage.intent is TriageIntent.POLICY_ACTION_REQUEST
        and resolution.action.action_type is ActionClassification.AUTO_RESOLVE
        and not pending
        and not triage.approval_submission_confirmed
    ):
        sentences = re.split(r"(?<=[.!?])\s+", text)
        sentences = [
            sentence
            for sentence in sentences
            if not re.search(
                r"\b(submitted|created)\b.{0,50}\b(request|approval)\b|"
                r"\b(request|approval)\b.{0,30}\bpending\b",
                sentence,
                flags=re.IGNORECASE,
            )
        ]
        safe_text = " ".join(sentences).strip()
        notice = (
            "No approval request has been created yet. If you want us to submit "
            "the request, explicitly confirm that the supplied details should be sent "
            "for review."
        )
        text = "\n\n".join(part for part in (safe_text, notice) if part)
    if "psk" not in state.get("redaction_types", ()):
        return resolution.model_copy(update={"draft_response": text})
    if "rotate" in text.lower():
        return resolution.model_copy(update={"draft_response": text})
    return resolution.model_copy(
        update={
            "draft_response": (
                f"{text}\n\nA pre-shared key was redacted from this conversation. "
                "Rotate and re-enter it on both peers; I cannot confirm whether "
                "the pasted value matches either configuration."
            ),
        }
    )


def diagnostics_has_verified_recovery(state: SupportGraphState) -> bool:
    diagnostics = state.get("diagnostics")
    if diagnostics is None or diagnostics.status is not EvidenceStatus.SUFFICIENT:
        return False
    return bool(diagnostics.observations)


def _canonicalize_resolution_claims(
    resolution: ResolutionOutput,
    available_refs: list[EvidenceRef],
) -> ResolutionOutput:
    exact = {reference.evidence_id: reference for reference in available_refs}
    claims = []
    for claim in resolution.claims:
        canonical_refs = []
        for reference in claim.evidence_refs:
            if reference.evidence_id in exact:
                canonical_refs.append(exact[reference.evidence_id])
                continue
            matches = [
                candidate
                for candidate in available_refs
                if (
                    candidate.source_id == reference.source_id
                    and candidate.source_type == reference.source_type
                )
            ]
            if not matches and reference.tool_name:
                matches = [
                    candidate
                    for candidate in available_refs
                    if candidate.tool_name == reference.tool_name
                ]
            if len(matches) == 1:
                canonical_refs.append(matches[0])
            else:
                canonical_refs.append(reference)
        claims.append(claim.model_copy(update={"evidence_refs": canonical_refs}))
    return resolution.model_copy(update={"claims": claims})


def finalize_response_node(state: SupportGraphState) -> SupportGraphState:
    action_result = state.get("action_result") or {}
    ticket_id = action_result.get("ticket_id")
    ticket_reused = action_result.get("ticket_reused") is True
    if state.get("final_response"):
        final_response = state["final_response"]
    else:
        final_response = state["resolution"].draft_response
    if ticket_id and ticket_id not in final_response:
        final_response = (
            f"{final_response}\n\nSupport ticket {ticket_id} "
            + (
                "was updated with this new information and remains open."
                if ticket_reused
                else "was created and is now open."
            )
        )
    return {**state, "final_response": final_response}
