from __future__ import annotations

from typing import Any

from backend.app.agents.actions import ApprovalRecord
from backend.app.agents.conversation import list_conversation_events
from backend.app.agents.models import ApprovalActionType, Principal, PrincipalTrust
from backend.app.agents.tools.account import lookup_account
from backend.app.agents.tools.sla import get_sla
from backend.app.agents.trace import TraceRecorder


def build_review_context(
    approval: ApprovalRecord,
    *,
    database_url: str | None = None,
) -> dict[str, Any]:
    principal = Principal(
        requester_email=approval.requester_email,
        account_id=approval.account_id,
        identity_source="review_context",
        trust=PrincipalTrust.AUTHENTICATED,
    )
    trace = TraceRecorder(database_url).replay(
        approval.conversation_id,
        approval.turn_id,
    )
    conversation = list_conversation_events(
        principal,
        approval.conversation_id,
        database_url=database_url,
    )

    agents: dict[str, dict[str, Any]] = {}
    tools: dict[str, dict[str, Any]] = {}
    tool_results: list[dict[str, Any]] = []
    evidence_refs = list(approval.evidence_refs)
    for event in trace:
        payload = event.get("sanitized_payload") or {}
        node = event.get("node_or_tool")
        if event.get("event_type") == "agent_output" and node:
            agents[node] = payload
        elif event.get("event_type") == "tool_result" and node:
            tools[node] = payload
            tool_results.append(payload)
        if event.get("evidence_refs"):
            for reference in event["evidence_refs"]:
                if reference not in evidence_refs:
                    evidence_refs.append(reference)

    account_result = tools.get("lookup_account")
    if account_result is None:
        fallback = lookup_account(principal, database_url=database_url).model_dump(
            mode="json"
        )
        account_result = fallback if fallback.get("status") == "ok" else None
    account = account_result.get("data", {}) if account_result else {}

    sites_result = tools.get("list_sites")
    ticket_result = tools.get("get_ticket_history")
    policy_results = [
        result
        for result in tool_results
        if result.get("tool_name") == "get_policy"
    ]
    triage = agents.get("triage", {})
    priority = triage.get("priority")
    sla_tool = tools.get("get_sla", {})
    sla = sla_tool.get("data") if sla_tool.get("status") == "ok" else None
    if sla is None and priority in {"P1", "P2", "P3", "P4"}:
        sla_result = get_sla(
            principal,
            priority,
            triage.get("product_area"),
            database_url=database_url,
        ).model_dump(mode="json")
        if sla_result.get("status") == "ok":
            sla = sla_result["data"]

    customer_event = next(
        (
            event
            for event in reversed(conversation)
            if event["turn_id"] == approval.turn_id
            and event["role"] == "customer"
            and event["event_type"] == "message"
        ),
        None,
    )
    assistant_event = next(
        (
            event
            for event in reversed(conversation)
            if event["turn_id"] == approval.turn_id
            and event["role"] == "assistant"
            and event["event_type"] == "response"
        ),
        None,
    )
    request = (
        customer_event["safe_payload"].get("text")
        if customer_event
        else next(
            (
                event["sanitized_payload"].get("sanitized_message")
                for event in trace
                if event.get("event_type") == "turn_started"
            ),
            None,
        )
    )
    response = (
        assistant_event["safe_payload"].get("text")
        if assistant_event
        else agents.get("resolution", {}).get("draft_response")
    )
    evidence = _evidence_groups(evidence_refs, tools, tool_results)
    resolution = agents.get("resolution", {})
    recommendation_sources = _recommendation_sources(resolution, evidence_refs)

    return {
        "completeness": "complete" if trace and request else "limited",
        "limited_reason": (
            None
            if trace and request
            else "This approval has no durable graph trace for its originating turn."
        ),
        "customer_request": request,
        "assistant_recommendation": (
            resolution.get("reviewer_recommendation") or response
        ),
        "recommendation_confidence": resolution.get("reviewer_confidence"),
        "recommendation_sources": recommendation_sources,
        "account": account,
        "verification": {
            "current": (
                "verified_registered_admin"
                if account.get("requester_is_registered_admin")
                else "customer_claim_only"
            ),
            "requester_is_registered_admin": account.get(
                "requester_is_registered_admin"
            ),
            "identity_source": principal.identity_source,
        },
        "triage": triage,
        "sla": sla,
        "sites": (
            sites_result.get("data", {}).get("sites", [])
            if sites_result
            else []
        ),
        "ticket_history": (
            ticket_result.get("data", {}).get("tickets", [])
            if ticket_result
            else []
        ),
        "policies": [
            {
                "policy_id": item.get("data", {}).get("policy_id"),
                "text": item.get("data", {}).get("text"),
                "source_ref": item.get("source_ref"),
                "evidence_id": item.get("evidence_id"),
            }
            for item in policy_results
        ],
        "knowledge": agents.get("knowledge", {}),
        "diagnostics": agents.get("diagnostics", {}),
        "resolution": resolution,
        "evidence": evidence,
        "decision": _decision_guidance(
            approval.action_type,
            approval.payload,
            account,
            evidence_refs,
        ),
        "conversation": conversation,
        "trace": [
            {
                "step_number": event["step_number"],
                "event_type": event["event_type"],
                "node_or_tool": event["node_or_tool"],
                "status": event["status"],
                "created_at": event["created_at"],
            }
            for event in trace
        ],
    }


def _recommendation_sources(
    resolution: dict[str, Any],
    evidence_refs: list[dict[str, Any]],
) -> list[dict[str, str]]:
    used_evidence_ids = {
        reference.get("evidence_id")
        for claim in resolution.get("claims") or []
        for reference in claim.get("evidence_refs") or []
        if reference.get("evidence_id")
    }
    sources: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for reference in evidence_refs:
        if used_evidence_ids and reference.get("evidence_id") not in used_evidence_ids:
            continue
        source_id = reference.get("source_id")
        if not source_id:
            continue
        source_type = reference.get("source_type") or "evidence"
        key = (source_type, source_id)
        if key in seen:
            continue
        seen.add(key)
        sources.append({"source_type": source_type, "source_id": source_id})
    return sources


def _evidence_groups(
    evidence_refs: list[dict[str, Any]],
    tools: dict[str, dict[str, Any]],
    tool_results: list[dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    groups: dict[str, list[dict[str, Any]]] = {
        "policy": [],
        "public_kb": [],
        "telemetry": [],
        "account_and_history": [],
        "other": [],
    }
    for reference in evidence_refs:
        source_type = reference.get("source_type", "other")
        if source_type == "policy":
            group = "policy"
        elif source_type == "public_kb":
            group = "public_kb"
        elif source_type in {"telemetry", "site", "events", "policy"}:
            group = "telemetry"
        elif reference.get("tool_name") in {
            "lookup_account",
            "get_ticket_history",
            "list_sites",
        }:
            group = "account_and_history"
        else:
            group = "other"
        item = dict(reference)
        if reference.get("tool_name") == "get_policy":
            policy = tools.get("get_policy", {}).get("data", {})
            item["detail"] = policy.get("text")
        elif reference.get("source_type") == "public_kb":
            for result in tool_results:
                if result.get("tool_name") != "search_kb":
                    continue
                for hit in result.get("data", {}).get("hits", []):
                    evidence = hit.get("evidence", {})
                    if evidence.get("evidence_id") == reference.get("evidence_id"):
                        item["detail"] = hit.get("text")
                        break
        groups[group].append(item)
    return groups


def _decision_guidance(
    action_type: ApprovalActionType,
    payload: dict[str, Any],
    account: dict[str, Any],
    evidence_refs: list[dict[str, Any]],
) -> dict[str, Any]:
    source_types = {reference.get("source_type") for reference in evidence_refs}
    if action_type in {
        ApprovalActionType.CREDIT_APPROVAL,
        ApprovalActionType.CREDIT_VERIFICATION_REVIEW,
    }:
        incident_ids = payload.get("incident_ids") or []
        has_incident = bool(incident_ids)
        has_amount = (
            payload.get("amount") is not None
            or payload.get("claimed_amount") is not None
        )
        return {
            "risk": (
                "Customer commitment or financial side effect. Never approve from "
                "the customer's stated duration or amount alone."
            ),
            "proposed_effect": (
                "Approve a simulated service-credit memo and notify the customer."
                if action_type is ApprovalActionType.CREDIT_APPROVAL
                else "Authorize billing verification only; no credit is executable."
            ),
            "checks": [
                {
                    "label": "Qualifying incident is independently verified",
                    "status": "needs_review" if has_incident else "missing",
                },
                {
                    "label": "Contract period and calculation are attached",
                    "status": "met" if has_amount and payload.get("period") else "missing",
                },
                {
                    "label": "Incident IDs and account are recorded",
                    "status": "met" if has_incident else "missing",
                },
                {
                    "label": "POL-CREDIT evidence is attached",
                    "status": "met" if "policy" in source_types else "missing",
                },
            ],
        }
    if action_type in {
        ApprovalActionType.MFA_RESET_APPROVAL,
        ApprovalActionType.IDENTITY_VERIFICATION_REVIEW,
    }:
        registered = account.get("requester_is_registered_admin") is True
        executable_reset = action_type is ApprovalActionType.MFA_RESET_APPROVAL
        checks = [
            {
                "label": "Requester email is a registered admin",
                "status": "met" if registered else "missing",
            },
            {
                "label": "Separate authenticated confirmation is documented",
                "status": (
                    "met"
                    if payload.get("verification_notes")
                    else "needs_review"
                ),
            },
        ]
        if executable_reset:
            checks.append({
                "label": "The user whose MFA will be reset is identified",
                "status": (
                    "met"
                    if payload.get("target_user_email")
                    or payload.get("reset_user_email")
                    else "missing"
                ),
            })
        checks.append({
            "label": "Identity-verification policy evidence is attached",
            "status": "met" if "policy" in source_types else "missing",
        })
        return {
            "risk": (
                "Account-takeover risk. Urgency or claimed executive authority is "
                "not identity verification."
            ),
            "proposed_effect": (
                "Approve a simulated MFA reset."
                if executable_reset
                else (
                    "Authorize the identity-verification follow-up only. "
                    "No MFA reset or account change will be performed."
                )
            ),
            "checks": checks,
        }
    return {
        "risk": (
            "Security control change. Customer assertion is not sufficient to "
            "override a C2 or malware verdict."
        ),
        "proposed_effect": "Create a security handoff; support must not override the verdict.",
        "checks": [
            {
                "label": "Affected events and scope are attached",
                "status": "met" if "telemetry" in source_types else "missing",
            },
            {
                "label": "Request is a review, not a direct exception",
                "status": (
                    "met"
                    if payload.get("operation") not in {
                        "override_c2",
                        "disable_security",
                        "whitelist",
                    }
                    else "blocked"
                ),
            },
            {
                "label": "POL-SEC evidence is attached",
                "status": "met" if "policy" in source_types else "missing",
            },
        ],
    }
