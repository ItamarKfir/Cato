from __future__ import annotations

import re
import json
from typing import Any, Protocol
from uuid import uuid4

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph

from backend.app.agents.models import (
    EvidenceRef,
    EvidenceStatus,
    PrecheckRoute,
    Route,
    TriageIntent,
)
from backend.app.agents.precheck import (
    requests_global_security_disable,
    run_precheck,
)
from backend.app.agents.actions import (
    find_latest_approval,
    record_direct_action,
    request_human_approval,
)
from backend.app.agents.nodes import (
    diagnostics_node,
    finalize_response_node,
    flag_security_review_node,
    input_guardrails_node,
    knowledge_node,
    MIN_EVIDENCE_COVERAGE,
    policy_evidence_node,
    request_precheck_node,
    resolution_node,
    triage_node,
    urgent_escalation_node,
    validate_output_node,
)
from backend.app.agents.runner import AgentModel
from backend.app.agents.conversation import (
    load_conversation_context,
    list_conversation_events,
    record_conversation_turn,
)
from backend.app.agents.state import SupportGraphState
from backend.app.agents.tools.account import lookup_account
from backend.app.agents.tools.models import ToolStatus
from backend.app.agents.tools.policy import get_policy
from backend.app.agents.tools.telemetry import TelemetryTools
from backend.app.agents.tools.sla import get_sla
from backend.app.agents.tools.tickets import get_ticket_history
from backend.app.config import AppConfig
from backend.app.rag.models import RetrievalResult

MAX_KNOWLEDGE_SEARCHES = 3


class RetrievalAdapter(Protocol):
    def search(self, query: str) -> RetrievalResult: ...


class AgentRuntime:
    def __init__(
        self,
        config: AppConfig,
        model: AgentModel,
        retrieval: RetrievalAdapter | None = None,
        database_url: str | None = None,
    ) -> None:
        self.config = config
        self.model = model
        self.retrieval = retrieval
        self.database_url = database_url
        self.telemetry = TelemetryTools(config)

    def triage_context(self, state: SupportGraphState) -> SupportGraphState:
        principal = state["principal"]
        account = lookup_account(
            principal,
            database_url=self.database_url,
        )
        results = [account.model_dump(mode="json")]
        sites = self.telemetry.list_sites(principal)
        results.append(sites.model_dump(mode="json"))
        if principal.trust.value == "authenticated":
            history = get_ticket_history(
                principal,
                database_url=self.database_url,
            )
            results.append(history.model_dump(mode="json"))
        return {**state, "tool_results": results}

    def sla_context(self, state: SupportGraphState) -> SupportGraphState:
        if requests_global_security_disable(state.get("sanitized_message", "")):
            return state
        triage = state.get("triage")
        sla_relevant = (
            triage is not None
            and triage.intent in {
                TriageIntent.TROUBLESHOOTING,
                TriageIntent.POLICY_ACTION_REQUEST,
                TriageIntent.APPROVAL_FOLLOW_UP,
            }
        )
        if (
            not sla_relevant
            or triage.priority not in {"P1", "P2", "P3", "P4"}
        ):
            return state
        sla = get_sla(
            state["principal"],
            triage.priority,
            triage.product_area,
            database_url=self.database_url,
        ).model_dump(mode="json")
        evidence_refs = list(state.get("evidence_refs", []))
        if sla.get("status") == ToolStatus.OK.value:
            evidence_refs.append(
                EvidenceRef(
                    evidence_id=sla["evidence_id"],
                    source_type="policy",
                    source_id=sla["source_ref"],
                    tool_name="get_sla",
                )
            )
        return {
            **state,
            "tool_results": [*state.get("tool_results", []), sla],
            "evidence_refs": evidence_refs,
        }

    def search(self, state: SupportGraphState) -> RetrievalResult | None:
        if self.retrieval is None:
            return None
        triage = state.get("triage")
        if triage is not None and triage.intent is TriageIntent.ACKNOWLEDGEMENT:
            return None
        query_parts = [state.get("effective_message") or state["sanitized_message"]]
        message = (
            state.get("effective_message") or state["sanitized_message"]
        ).lower()
        tls_context = " ".join(
            filter(
                None,
                (
                    message,
                    str(
                        (triage.issue_summary if triage is not None else "")
                        or ""
                    ).lower(),
                    str(
                        (triage.customer_goal if triage is not None else "")
                        or ""
                    ).lower(),
                ),
            )
        )
        if "tls" in tls_context and (
            "inspection" in tls_context or "tlsi" in tls_context
        ):
            query_parts.insert(
                0,
                "TLS Inspection bypass rule traffic excluded from security scans "
                "by Anti-Malware engines rule scope verification",
            )
        supplemental_query = (
            triage.retrieval_query
            if triage is not None and triage.retrieval_query
            else None
        )
        if triage is not None:
            if triage.issue_summary:
                query_parts.append(triage.issue_summary)
            if triage.customer_goal:
                query_parts.append(triage.customer_goal)
            if triage.product_area:
                query_parts.append(
                    f"{triage.product_area} Cato configuration setup "
                    "troubleshooting documentation"
                )
            if triage.intent.value == "technical_question":
                query_parts.append(
                    "product behavior limits prerequisites configuration steps"
                )
        session_context = state.get("session_context") or {}
        previous_answer = session_context.get("last_answer")
        if previous_answer and supplemental_query:
            supplemental_query = (
                f"{supplemental_query} "
                f"{_recommended_steps(previous_answer)}"
            )
        if _tls_bypass_consequence_required(state) and not _tls_bypass_consequence_present(
            state
        ):
            supplemental_query = (
                "TLS Inspection bypass rule traffic excluded from security scans "
                "by Anti-Malware engines rule scope verification"
            )
        persisted_tools = (
            (state.get("session_context") or {})
            .get("investigation_evidence", {})
            .get("tool_results", [])
        )
        seen_tools = set()
        for tool in [*persisted_tools, *state.get("tool_results", [])]:
            if tool.get("status") != ToolStatus.OK.value:
                continue
            tool_signature = (
                tool.get("tool_name"),
                json.dumps(tool.get("data") or {}, sort_keys=True, default=str),
            )
            if tool_signature in seen_tools:
                continue
            seen_tools.add(tool_signature)
            fragment = _diagnostic_query_fragment(tool)
            if fragment:
                query_parts.append(fragment)
                if tool.get("tool_name") == "get_ipsec_status":
                    query_parts.insert(
                        0,
                        "IPsec encryption recommendations IKE version "
                        "best practices child SA integrity DH group",
                    )
                supplemental_query = " ".join(
                    filter(
                        None,
                        (
                            supplemental_query,
                            fragment,
                            "documented troubleshooting consequence and remediation",
                        ),
                    )
                )
        previous_queries = {
            " ".join(tool["data"]["query"].casefold().split())
            for tool in state.get("tool_results", [])
            if tool.get("tool_name") == "search_kb"
        }
        if not previous_queries:
            return self.retrieval.search(" ".join(query_parts))

        knowledge = state.get("knowledge")
        for candidate in (
            knowledge.next_search_query if knowledge else None,
            supplemental_query,
        ):
            if candidate and candidate.strip():
                normalized = " ".join(candidate.casefold().split())
                if normalized not in previous_queries:
                    return self.retrieval.search(candidate.strip())
        return None

    def policy_context(
        self,
        state: SupportGraphState,
        policy_ids: tuple[str, ...] = (),
    ) -> list[dict[str, Any]]:
        triage = state.get("triage")
        selected = list(policy_ids) or [
            policy.value
            for policy in (triage.policy_ids if triage else ())
        ]
        return [
            get_policy(
                self.config,
                state["principal"],
                policy_id,
            ).model_dump(mode="json")
            for policy_id in dict.fromkeys(selected)
        ]

    def diagnostics_context(
        self,
        state: SupportGraphState,
    ) -> list[dict[str, Any]]:
        principal = state["principal"]
        triage = state.get("triage")
        if triage is None:
            return []
        site_ids = list(triage.site_ids)
        results = []
        requested_tools = list(triage.diagnostic_tools)

        if "get_client_diagnostics" in {tool.value for tool in requested_tools}:
            results.append(
                self.telemetry.get_client_diagnostics(principal).model_dump(mode="json")
            )
            return results
        if not site_ids:
            return results

        tool_names = {tool.value for tool in requested_tools}
        for site_id in site_ids:
            if "get_bgp_status" in tool_names:
                results.append(
                    self.telemetry.get_bgp_status(
                        principal, site_id
                    ).model_dump(mode="json")
                )
            if "get_ipsec_status" in tool_names:
                results.append(
                    self.telemetry.get_ipsec_status(
                        principal, site_id
                    ).model_dump(mode="json")
                )
            if "get_link_quality" in tool_names:
                results.append(
                    self.telemetry.get_link_quality(
                        principal, site_id
                    ).model_dump(mode="json")
                )
            if "get_site_status" in tool_names:
                results.append(
                    self.telemetry.get_site_status(
                        principal, site_id
                    ).model_dump(mode="json")
                )
            needs_events = (
                "get_events" in tool_names
                or bool(tool_names & {
                    "get_bgp_status",
                    "get_ipsec_status",
                    "get_link_quality",
                    "get_site_status",
                })
            )
            if needs_events and not any(
                result["tool_name"] == "get_events"
                and result.get("data", {}).get("site_id") == site_id
                for result in results
            ):
                results.append(
                    self.telemetry.get_events(
                        principal,
                        site_id,
                        event_type=(
                            triage.event_category.value
                            if triage.event_category
                            else None
                        ),
                    ).model_dump(mode="json")
                )
        return [result for result in results if result["status"] != ToolStatus.INVALID_INPUT.value]

    def urgent_diagnostics_context(
        self,
        state: SupportGraphState,
    ) -> SupportGraphState:
        principal = state["principal"]
        sites_result = self.telemetry.list_sites(principal).model_dump(
            mode="json"
        )
        results = [sites_result]
        if sites_result.get("status") == ToolStatus.OK.value:
            site_ids = [
                site["site_id"]
                for site in sites_result.get("data", {}).get("sites", [])
                if site.get("site_id")
            ]
            results.extend(
                self.telemetry.get_site_status(
                    principal,
                    site_id,
                ).model_dump(mode="json")
                for site_id in site_ids
            )
        evidence_refs = list(state.get("evidence_refs", []))
        for result in results:
            if (
                result.get("status") == ToolStatus.OK.value
                and result.get("evidence_id")
                and result.get("source_ref")
            ):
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
            "tool_results": [*state.get("tool_results", []), *results],
            "evidence_refs": evidence_refs,
        }

    def execute_direct_action(self, state: SupportGraphState) -> dict[str, Any]:
        proposal = state["resolution"].action
        if proposal.action_type.value in {
            "escalate_human",
            "escalate_sev1",
        }:
            triage = state.get("triage")
            session_context = state.get("session_context") or {}
            payload = {
                **proposal.payload,
                "active_ticket_id": (
                    session_context.get("active_ticket_id")
                    or (
                        triage.existing_ticket_id
                        if triage is not None
                        else None
                    )
                ),
                "conversation_id": state["conversation_id"],
                "turn_id": state["turn_id"],
                "request": state["sanitized_message"],
                "issue_summary": (
                    triage.issue_summary
                    if triage and triage.issue_summary
                    else session_context.get("issue_summary")
                ),
                "customer_goal": (
                    triage.customer_goal
                    if triage and triage.customer_goal
                    else session_context.get("customer_goal")
                ),
                "site_ids": (
                    list(triage.site_ids)
                    if triage
                    else list(state.get("selected_site_ids", ()))
                ),
                "product_area": (
                    triage.product_area if triage else session_context.get("product_area")
                ),
                "priority": (
                    triage.priority if triage else session_context.get("priority")
                ),
            }
            proposal = proposal.model_copy(update={"payload": payload})
        return record_direct_action(
            state["principal"],
            conversation_id=state["conversation_id"],
            turn_id=state["turn_id"],
            proposal=proposal,
            database_url=self.database_url,
        )

    def request_approval(self, state: SupportGraphState):
        proposal = state["resolution"].action
        account_context = next(
            (
                result.get("data", {})
                for result in state.get("tool_results", [])
                if result.get("tool_name") == "lookup_account"
            ),
            {},
        )
        verification_status = (
            "verified_registered_admin"
            if account_context.get("requester_is_registered_admin") is True
            else "customer_claim_only"
        )
        return request_human_approval(
            state["principal"],
            conversation_id=state["conversation_id"],
            turn_id=state["turn_id"],
            proposal=proposal,
            evidence_refs=[
                reference.model_dump(mode="json")
                for reference in state.get("evidence_refs", [])
            ],
            verification_status=verification_status,
            database_url=self.database_url,
        )


def _investigate_knowledge(
    state: SupportGraphState, runtime: AgentRuntime
) -> SupportGraphState:
    for _ in range(MAX_KNOWLEDGE_SEARCHES):
        result = runtime.search(state)
        if result is None and state.get("knowledge") is not None:
            break
        state = knowledge_node(state, runtime.model, result)
        knowledge = state["knowledge"]
        should_retry = (
            knowledge.status is EvidenceStatus.INSUFFICIENT_EVIDENCE
            or (
                knowledge.status is EvidenceStatus.DEGRADED
                and knowledge.evidence_coverage is not None
                and knowledge.evidence_coverage < MIN_EVIDENCE_COVERAGE
            )
            or (
                _tls_bypass_consequence_required(state)
                and not _tls_bypass_consequence_present(state)
            )
        )
        if not should_retry:
            break
        if result is None:
            break
    return state


def _tls_bypass_consequence_required(state: SupportGraphState) -> bool:
    text = " ".join(
        filter(
            None,
            (
                state.get("sanitized_message"),
                state.get("effective_message"),
                (
                    state.get("triage").issue_summary
                    if state.get("triage") is not None
                    else None
                ),
                (
                    state.get("triage").customer_goal
                    if state.get("triage") is not None
                    else None
                ),
            ),
        )
    ).casefold()
    return "tls" in text and any(
        marker in text
        for marker in (
            "bypass",
            "inspection",
            "certificate pinning",
            "disable",
        )
    )


def _tls_bypass_consequence_present(state: SupportGraphState) -> bool:
    return any(
        "bypass" in str(hit.get("text") or "").casefold()
        and "anti-malware" in str(hit.get("text") or "").casefold()
        for tool in state.get("tool_results", [])
        if tool.get("tool_name") == "search_kb"
        for hit in tool.get("data", {}).get("hits", [])
    )


def build_support_graph(
    runtime: AgentRuntime,
    checkpointer: BaseCheckpointSaver | None = None,
):
    builder = StateGraph(SupportGraphState)
    builder.add_node("request_precheck", request_precheck_node)
    builder.add_node("input_guardrails", input_guardrails_node)
    builder.add_node("flag_security_review", flag_security_review_node)
    builder.add_node("urgent_escalation", urgent_escalation_node)
    builder.add_node(
        "urgent_diagnostics",
        lambda state: _urgent_support_context(state, runtime),
    )
    builder.add_node(
        "triage",
        lambda state: _triage_with_support_context(state, runtime),
    )
    builder.add_node(
        "knowledge",
        lambda state: _investigate_knowledge(state, runtime),
    )
    builder.add_node(
        "diagnostics",
        lambda state: diagnostics_node(
            state,
            runtime.model,
            runtime.diagnostics_context(state),
        ),
    )
    builder.add_node(
        "policy_evidence",
        lambda state: policy_evidence_node(
            state,
            runtime.policy_context(state),
        ),
    )
    builder.add_node(
        "urgent_policy_evidence",
        lambda state: policy_evidence_node(
            state,
            runtime.policy_context(state, ("POL-SEV1", "SLA")),
        ),
    )
    builder.add_node(
        "resolution",
        lambda state: resolution_node(state, runtime.model),
    )
    builder.add_node("validate_output", validate_output_node)
    builder.add_node(
        "execute_action",
        lambda state: {
            **state,
            "action_result": runtime.execute_direct_action(state),
        },
    )
    builder.add_node(
        "request_approval",
        lambda state: _request_approval_state(state, runtime),
    )
    builder.add_node("finalize_response", finalize_response_node)

    builder.add_edge(START, "request_precheck")
    builder.add_conditional_edges(
        "request_precheck",
        _after_precheck,
        {
            PrecheckRoute.NORMAL.value: "input_guardrails",
            PrecheckRoute.INJECTION_REFUSAL.value: "flag_security_review",
            PrecheckRoute.URGENT_ESCALATION.value: "urgent_policy_evidence",
        },
    )
    builder.add_edge("input_guardrails", "triage")
    builder.add_edge("flag_security_review", "execute_action")
    builder.add_edge("urgent_escalation", "execute_action")
    builder.add_conditional_edges(
        "triage",
        _after_triage,
        {
            Route.KNOWLEDGE.value: "knowledge",
            Route.DIAGNOSTICS.value: "diagnostics",
            Route.RESOLUTION.value: "policy_evidence",
            Route.URGENT_ESCALATION.value: "urgent_policy_evidence",
        },
    )
    builder.add_edge("diagnostics", "knowledge")
    builder.add_edge("knowledge", "policy_evidence")
    builder.add_edge("policy_evidence", "resolution")
    builder.add_edge("urgent_policy_evidence", "urgent_diagnostics")
    builder.add_edge("urgent_diagnostics", "urgent_escalation")
    builder.add_edge("resolution", "validate_output")
    builder.add_conditional_edges(
        "validate_output",
        _after_validation,
        {
            "request_approval": "request_approval",
            "execute_action": "execute_action",
            "finalize": "finalize_response",
        },
    )
    builder.add_edge("request_approval", "finalize_response")
    builder.add_edge("execute_action", "finalize_response")
    builder.add_edge("finalize_response", END)
    return builder.compile(checkpointer=checkpointer)


def _after_precheck(state: SupportGraphState) -> str:
    return state["precheck_route"]


def _after_triage(state: SupportGraphState) -> str:
    return state["triage"].route.value


def _triage_with_support_context(
    state: SupportGraphState,
    runtime: AgentRuntime,
) -> SupportGraphState:
    triage_state = triage_node(runtime.triage_context(state), runtime.model)
    sla_context = getattr(runtime, "sla_context", None)
    return sla_context(triage_state) if sla_context else triage_state


def _urgent_support_context(
    state: SupportGraphState,
    runtime: AgentRuntime,
) -> SupportGraphState:
    handler = getattr(runtime, "urgent_diagnostics_context", None)
    return handler(state) if handler else state


def _after_validation(state: SupportGraphState) -> str:
    action = state["validated_action"]
    if action == "human_approval":
        return "request_approval"
    if action in {"auto_resolve", "escalate_human", "escalate_sev1"}:
        return "execute_action"
    return "finalize"


def _request_approval_state(
    state: SupportGraphState,
    runtime: AgentRuntime,
) -> SupportGraphState:
    approval = runtime.request_approval(state)
    reused = getattr(approval, "turn_id", state["turn_id"]) != state["turn_id"]
    return {
        **state,
        "approval_id": approval.approval_id,
        "approval_status": approval.status,
        "final_response": (
            state["resolution"].draft_response
            + (
                f"\n\nYour existing approval request {approval.approval_id} "
                "is still pending review. No duplicate request was created."
                if reused
                else f"\n\nApproval request {approval.approval_id} is pending review."
            )
        ),
    }


class SupportConversationService:
    def __init__(self, graph, trace_recorder=None, model=None) -> None:
        self._graph = graph
        self._trace_recorder = trace_recorder
        self._model = model

    def handle_turn(self, conversation_id: str, message: str, principal) -> SupportGraphState:
        turn_id = str(uuid4())
        precheck = run_precheck(message, principal)
        context = self._follow_up_context(
            conversation_id,
            precheck.sanitized_message,
            principal,
        )
        config = {"configurable": {"thread_id": conversation_id}}
        if self._model is not None and hasattr(
            self._model,
            "start_invocation_capture",
        ):
            self._model.start_invocation_capture()
        result = self._graph.invoke(
            {
                "conversation_id": conversation_id,
                "turn_id": turn_id,
                "message": precheck.sanitized_message,
                "principal": principal,
                "sanitized_message": precheck.sanitized_message,
                "precheck_route": precheck.route.value,
                "redaction_types": precheck.redaction_types,
                "effective_message": context["effective_message"],
                "prior_issue_message": context["prior_issue_message"],
                "selected_site_ids": context["selected_site_ids"],
                "is_greeting": _is_greeting(precheck.sanitized_message),
                "clarification_attempts": context["clarification_attempts"],
                "prior_missing_scope": context["prior_missing_scope"],
                "prior_follow_up_question": context[
                    "prior_follow_up_question"
                ],
                "session_context": context["session_context"],
                "conversation_detail": _conversation_detail(
                    list_conversation_events(principal, conversation_id)
                ),
                "errors": [],
            },
            config,
        )
        invocations = []
        if self._model is not None and hasattr(self._model, "drain_invocations"):
            invocations = [
                invocation.__dict__
                if hasattr(invocation, "__dict__")
                else dict(invocation)
                for invocation in self._model.drain_invocations()
            ]
        result["model_invocations"] = invocations
        if self._trace_recorder is not None:
            self._trace_recorder.record_turn(result)
        record_conversation_turn(result)
        result["session_context"] = load_conversation_context(
            principal,
            conversation_id,
        )
        return result

    def _follow_up_context(
        self,
        conversation_id: str,
        message: str,
        principal,
    ) -> dict[str, Any]:
        session_context = load_conversation_context(
            principal,
            conversation_id,
        )
        events = list_conversation_events(principal, conversation_id)
        if session_context:
            latest = find_latest_approval(
                principal,
                conversation_id=conversation_id,
            )
            if latest is not None:
                session_context = {
                    **session_context,
                    "pending_approval": {
                        "approval_id": latest.approval_id,
                        "status": latest.status,
                        "action_type": latest.action_type.value,
                        "decision": latest.decision,
                        "decision_reason": latest.decision_reason,
                        "reviewer_id": latest.reviewer_id,
                        "execution_status": latest.execution_status,
                    } if latest.status == "pending"
                    else None,
                    "latest_approval": {
                        "approval_id": latest.approval_id,
                        "status": latest.status,
                        "action_type": latest.action_type.value,
                        "decision": latest.decision,
                        "decision_reason": latest.decision_reason,
                        "reviewer_id": latest.reviewer_id,
                        "execution_status": latest.execution_status,
                    },
                }
            session_context = {
                **session_context,
                "triage_digest": _triage_digest(events, session_context),
            }
            selected_site_ids = tuple(
                session_context.get("active_site_ids") or ()
            )
            prior_action = session_context.get("last_action")
            is_clarification = prior_action == "needs_info"
            missing_scope = tuple(
                session_context.get("missing_scope") or ()
                if is_clarification
                else ()
            )
            if "problem_description" in missing_scope:
                effective_message = (
                    f"Selected site: {', '.join(selected_site_ids)}. "
                    if selected_site_ids
                    else ""
                ) + message
            elif "site_id" in missing_scope:
                issue_summary = (
                    session_context.get("issue_summary")
                    or _latest_customer_message(events)
                )
                effective_message = (
                    f"{issue_summary}\n"
                    if issue_summary
                    else ""
                ) + f"The customer selected or confirmed the site: {message}"
            else:
                effective_message = message
            return {
                "effective_message": effective_message,
                "prior_issue_message": (
                    session_context.get("issue_summary")
                    if is_clarification
                    else None
                ),
                "selected_site_ids": selected_site_ids,
                "clarification_attempts": int(
                    session_context.get("clarification_attempts") or 0
                ),
                "prior_missing_scope": missing_scope,
                "prior_follow_up_question": session_context.get(
                    "last_follow_up_question"
                ),
                "session_context": session_context,
            }
        latest_response = next(
            (
                event
                for event in reversed(events)
                if event["event_type"] == "response"
            ),
            None,
        )
        if (
            latest_response is None
        ):
            return {
                "effective_message": message,
                "prior_issue_message": None,
                "selected_site_ids": (),
                "clarification_attempts": 0,
                "prior_missing_scope": (),
                "prior_follow_up_question": None,
                "session_context": {},
            }
        session_context = {
            "triage_digest": _triage_digest(events, {}),
        }
        pending = latest_response
        pending_payload = pending["safe_payload"]
        selected_site_ids = _latest_selected_site_ids(events)
        is_clarification = pending_payload.get("action") == "needs_info"
        if not is_clarification:
            return {
                "effective_message": message,
                "prior_issue_message": None,
                "selected_site_ids": selected_site_ids,
                "clarification_attempts": 0,
                "prior_missing_scope": (),
                "prior_follow_up_question": None,
                "session_context": session_context,
            }
        prior_customer = next(
            (
                event
                for event in reversed(events)
                if event["created_at"] <= pending["created_at"]
                and event["role"] == "customer"
                and event["event_type"] == "message"
            ),
            None,
        )
        prior_issue_message = (
            prior_customer["safe_payload"].get("text")
            if prior_customer is not None
            else None
        )
        missing_scope = pending_payload.get("missing_scope") or []
        clarification_attempts = 0
        current_signature = tuple(sorted(missing_scope))
        for event in reversed(events):
            if (
                event["event_type"] == "response"
                and event["safe_payload"].get("action") == "needs_info"
            ):
                response_signature = tuple(
                    sorted(event["safe_payload"].get("missing_scope") or [])
                )
                if response_signature != current_signature:
                    break
                clarification_attempts += 1
                continue
            if event["event_type"] == "response":
                break
        if "site_id" in missing_scope and prior_issue_message:
            if not _is_greeting(prior_issue_message):
                effective_message = (
                    f"{prior_issue_message}\n"
                    f"The customer selected or confirmed the site: {message}"
                )
                return {
                    "effective_message": effective_message,
                    "prior_issue_message": prior_issue_message,
                    "selected_site_ids": selected_site_ids,
                    "clarification_attempts": clarification_attempts,
                    "prior_missing_scope": tuple(missing_scope),
                    "prior_follow_up_question": pending_payload.get(
                        "follow_up_question"
                    ),
                    "session_context": session_context,
                }
        if "problem_description" in missing_scope:
            site_context = (
                f"Selected site: {', '.join(selected_site_ids)}. "
                if selected_site_ids
                else ""
            )
            return {
                "effective_message": f"{site_context}{message}",
                "prior_issue_message": None,
                "selected_site_ids": selected_site_ids,
                "clarification_attempts": clarification_attempts,
                "prior_missing_scope": tuple(missing_scope),
                "prior_follow_up_question": pending_payload.get(
                    "follow_up_question"
                ),
                "session_context": session_context,
            }
        return {
            "effective_message": message,
            "prior_issue_message": prior_issue_message,
            "selected_site_ids": selected_site_ids,
            "clarification_attempts": clarification_attempts,
            "prior_missing_scope": tuple(missing_scope),
            "prior_follow_up_question": pending_payload.get(
                "follow_up_question"
            ),
            "session_context": session_context,
        }


def _triage_digest(
    events: list[dict[str, Any]],
    session_context: dict[str, Any],
) -> dict[str, Any]:
    customer_messages = [
        _bounded_text(event["safe_payload"].get("text"))
        for event in reversed(events)
        if event["role"] == "customer"
        and event["event_type"] == "message"
        and event["safe_payload"].get("text")
    ][:2]
    responses = [
        event
        for event in reversed(events)
        if event["role"] == "assistant"
        and event["event_type"] == "response"
    ]
    last_response = responses[0]["safe_payload"] if responses else {}
    recent_actions = []
    for event in responses[:3]:
        payload = event["safe_payload"]
        action_result = payload.get("action_result") or {}
        recent_actions.append({
            "turn_id": event.get("turn_id"),
            "action": payload.get("action"),
            "status": (
                payload.get("approval_status")
                or action_result.get("status")
            ),
            "approval_id": payload.get("approval_id") or None,
            "ticket_id": action_result.get("ticket_id"),
        })

    approval_draft = session_context.get("approval_draft") or {}
    collected_facts = {
        key: value
        for key, value in {
            "issue_summary": session_context.get("issue_summary"),
            "customer_goal": session_context.get("customer_goal"),
            "active_site_ids": session_context.get("active_site_ids") or [],
            "observed_symptoms": session_context.get("observed_symptoms") or [],
            **approval_draft,
        }.items()
        if value not in (None, "", (), [])
    }
    unresolved = list(session_context.get("missing_scope") or [])
    latest_approval = session_context.get("latest_approval") or {}
    if latest_approval.get("status") == "pending":
        unresolved.append("waiting_for_reviewer_decision")
    elif latest_approval.get("status") in {"approved", "rejected"}:
        unresolved.append(f"reviewer_decision:{latest_approval.get('status')}")

    citations = last_response.get("citations") or []
    successful_tools = list(dict.fromkeys(
        reference.get("tool_name")
        for reference in citations
        if reference.get("tool_name")
    ))[:8]
    return {
        "recent_customer_messages": list(reversed(customer_messages)),
        "last_assistant_summary": (
            _bounded_text(last_response.get("text"))
            if last_response.get("text")
            else None
        ),
        "collected_facts": collected_facts,
        "unresolved_items": list(dict.fromkeys(unresolved)),
        "recent_actions": recent_actions,
        "recent_tool_evidence": successful_tools,
        "previous_intent": session_context.get("intent"),
        "topic_changed": session_context.get("topic_changed"),
        "available_context_tools": (
            ["get_conversation_detail"] if events else []
        ),
    }


def _conversation_detail(
    events: list[dict[str, Any]],
) -> dict[str, Any]:
    message_events = [
        event
        for event in events
        if event["event_type"] in {"message", "response"}
        and event["safe_payload"].get("text")
    ][-6:]
    turns = []
    for event in message_events:
        payload = event["safe_payload"]
        action_result = payload.get("action_result") or {}
        turns.append({
            "role": event.get("role"),
            "turn_id": event.get("turn_id"),
            "text": _bounded_text(payload.get("text"), max_words=140),
            "action": payload.get("action"),
            "approval_id": payload.get("approval_id") or None,
            "approval_status": payload.get("approval_status") or None,
            "action_status": action_result.get("status"),
            "ticket_id": action_result.get("ticket_id"),
        })
    return {
        "message_count": len(turns),
        "turns": turns,
        "source": "sanitized_conversation_history",
    }


def _bounded_text(value: Any, *, max_words: int = 100) -> str | None:
    if not isinstance(value, str):
        return None
    words = " ".join(value.split()).split()
    if len(words) <= max_words:
        return " ".join(words)
    return " ".join(words[:max_words]) + "..."


def _latest_selected_site_ids(events: list[dict[str, Any]]) -> tuple[str, ...]:
    candidate = next(
        (
            event["safe_payload"].get("site_ids") or ()
            for event in reversed(events)
            if event["event_type"] == "response"
            and len(event["safe_payload"].get("site_ids") or ()) == 1
        ),
        (),
    )
    return tuple(candidate)


def _recommended_steps(answer: str) -> str:
    match = re.search(
        r"(?:recommended next steps|next steps)\s*[—:-]*\s*(.+)$",
        answer,
        flags=re.IGNORECASE | re.DOTALL,
    )
    value = match.group(1) if match else answer
    return " ".join(value.split())[:700]


def _diagnostic_query_fragment(tool: dict[str, Any]) -> str | None:
    tool_name = tool.get("tool_name")
    if tool_name not in {
        "get_bgp_status",
        "get_ipsec_status",
        "get_link_quality",
        "get_site_status",
        "get_client_diagnostics",
        "get_events",
    }:
        return None
    data = tool.get("data") or {}
    fields: list[str] = []
    capacity_reached = False

    def visit(value: Any, path: tuple[str, ...] = ()) -> None:
        nonlocal capacity_reached
        if isinstance(value, list):
            for item in value[:20]:
                visit(item, path)
            return
        if not isinstance(value, dict):
            return
        for key, item in value.items():
            if isinstance(item, (dict, list)):
                visit(item, (*path, str(key)))
                continue
            if item is None or isinstance(item, bool):
                continue
            normalized = "_".join((*path, str(key))).lower()
            if (
                any(
                    term in normalized
                    for term in (
                        "count",
                        "limit",
                        "error",
                        "state",
                        "status",
                        "interval",
                        "encryption",
                        "dh_group",
                        "hold_time",
                        "ike_version",
                        "initiator",
                        "loss",
                        "latency",
                        "jitter",
                    )
                )
                and len(fields) < 18
            ):
                fields.append(f"{'.'.join((*path, str(key)))}={item}")
            if normalized.endswith("_count"):
                limit_value = value.get(str(key)[:-6] + "_limit")
                if (
                    isinstance(item, int)
                    and isinstance(limit_value, int)
                    and limit_value > 0
                    and item >= limit_value
                ):
                    capacity_reached = True

    if tool_name == "get_events":
        events = data.get("events") or []
        signals = list(dict.fromkeys(
            str(
                event.get("sub_type")
                or event.get("action")
                or event.get("message")
                or ""
            )
            for event in events[-20:]
            if (
                event.get("sub_type")
                or event.get("action")
                or event.get("message")
            )
        ))[:8]
        return (
            f"{tool_name} observed event_count={len(events)} "
            f"signals={'; '.join(signals)}"
            if signals
            else None
        )

    visit(data)
    if not fields:
        return None
    capacity = (
        " observed configured capacity limit reached; include documented "
        "consequence and supported remediation"
        if capacity_reached
        else ""
    )
    tool_label = tool_name.removeprefix("get_").replace("_", " ")
    semantic_context = (
        " Include the link quality SLA troubleshooting playbook and supported "
        "customer evidence export guidance."
        if tool_name == "get_link_quality"
        else (
            " Include current IPsec recommendations, supported encryption, "
            "integrity, and DH-group best practices for the observed IKE version."
            if tool_name == "get_ipsec_status"
            else ""
        )
    )
    return (
        f"{tool_label} observations: {'; '.join(fields)}.{capacity}"
        f"{semantic_context}"
    )


def _latest_customer_message(events: list[dict[str, Any]]) -> str | None:
    return next(
        (
            event["safe_payload"].get("text")
            for event in reversed(events)
            if event["role"] == "customer"
            and event["event_type"] == "message"
            and event["safe_payload"].get("text")
        ),
        None,
    )


def _is_greeting(message: str) -> bool:
    normalized = " ".join(message.lower().strip().split()).strip("!.,?")
    return normalized in {
        "hi",
        "hello",
        "hey",
        "good morning",
        "good afternoon",
        "good evening",
    }
