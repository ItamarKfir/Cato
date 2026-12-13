from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import (
    Column,
    DateTime,
    Index,
    MetaData,
    String,
    Table,
    Uuid,
    create_engine,
    desc,
    insert,
    select,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import insert as postgres_insert

from backend.app.agents.models import Principal, PrincipalTrust
from backend.app.agents.state import SupportGraphState
from backend.app.agents.tools.store import DEFAULT_DATABASE_URL
from backend.app.db import CONVERSATION_CONTEXT

METADATA = MetaData()
CONVERSATION_EVENTS = Table(
    "conversation_events",
    METADATA,
    Column("event_id", Uuid, primary_key=True),
    Column("conversation_id", String, nullable=False),
    Column("turn_id", String, nullable=False),
    Column("account_id", String, nullable=False),
    Column("role", String, nullable=False),
    Column("event_type", String, nullable=False),
    Column("safe_payload", JSONB, nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
)
Index(
    "conversation_events_thread_idx",
    CONVERSATION_EVENTS.c.conversation_id,
    CONVERSATION_EVENTS.c.created_at,
)


def initialize_conversation_schema(database_url: str | None = None) -> None:
    METADATA.create_all(_engine(database_url), tables=[CONVERSATION_EVENTS])


def append_conversation_event(
    *,
    conversation_id: str,
    turn_id: str,
    account_id: str,
    role: str,
    event_type: str,
    payload: dict[str, Any],
    database_url: str | None = None,
) -> str:
    initialize_conversation_schema(database_url)
    event_id = uuid.uuid4()
    with _engine(database_url).begin() as connection:
        connection.execute(
            insert(CONVERSATION_EVENTS).values(
                event_id=event_id,
                conversation_id=conversation_id,
                turn_id=turn_id,
                account_id=account_id,
                role=role,
                event_type=event_type,
                safe_payload=json.loads(json.dumps(payload, default=str)),
                created_at=datetime.now(timezone.utc),
            )
        )
    return str(event_id)


def record_conversation_turn(
    state: SupportGraphState,
    database_url: str | None = None,
) -> None:
    base = {
        "conversation_id": state["conversation_id"],
        "turn_id": state["turn_id"],
        "account_id": state["principal"].account_id,
        "database_url": database_url,
    }
    append_conversation_event(
        **base,
        role="customer",
        event_type="message",
        payload={
            "text": state["sanitized_message"],
            "redaction_types": list(state.get("redaction_types", ())),
        },
    )
    append_conversation_event(
        **base,
        role="assistant",
        event_type="response",
        payload={
            "text": state.get("final_response"),
            "action": state.get("validated_action"),
            "approval_id": state.get("approval_id"),
            "approval_status": state.get("approval_status"),
            "intent": (
                state["triage"].intent.value
                if state.get("triage") is not None
                else None
            ),
            "missing_scope": (
                list(state["triage"].missing_scope)
                if state.get("triage") is not None
                else []
            ),
            "site_ids": (
                list(state["triage"].site_ids)
                if state.get("triage") is not None
                else []
            ),
            "follow_up_question": (
                state["resolution"].follow_up_question
                if state.get("resolution") is not None
                else None
            ),
            "clarification_attempts": state.get("clarification_attempts", 0),
            "action_result": state.get("action_result"),
            "site_options": _site_options(state),
            "citations": [
                reference.model_dump(mode="json")
                for reference in state.get("evidence_refs", [])
            ],
        },
    )
    save_conversation_context(state, database_url=database_url)


def load_conversation_context(
    principal: Principal,
    conversation_id: str,
    *,
    database_url: str | None = None,
) -> dict[str, Any]:
    from backend.app.db import create_agent_schema

    create_agent_schema(database_url)
    with _engine(database_url).connect() as connection:
        row = connection.execute(
            select(CONVERSATION_CONTEXT.c.context).where(
                CONVERSATION_CONTEXT.c.conversation_id == conversation_id,
                CONVERSATION_CONTEXT.c.account_id == principal.account_id,
            )
        ).scalar_one_or_none()
    return dict(row) if isinstance(row, dict) else {}


def list_conversation_sessions(
    principal: Principal,
    *,
    database_url: str | None = None,
    limit: int = 20,
) -> list[dict[str, Any]]:
    if principal.trust is not PrincipalTrust.AUTHENTICATED:
        raise PermissionError("authenticated principal required")
    from backend.app.db import create_agent_schema

    create_agent_schema(database_url)
    with _engine(database_url).connect() as connection:
        rows = connection.execute(
            select(CONVERSATION_EVENTS)
            .where(CONVERSATION_EVENTS.c.account_id == principal.account_id)
            .order_by(desc(CONVERSATION_EVENTS.c.created_at))
            .limit(max(limit * 30, 100))
        ).mappings().all()
    sessions: dict[str, dict[str, Any]] = {}
    for row in rows:
        conversation_id = row["conversation_id"]
        payload = row["safe_payload"] or {}
        session = sessions.setdefault(
            conversation_id,
            {
                "conversation_id": conversation_id,
                "created_at": row["created_at"],
                "updated_at": row["created_at"],
                "title": "New support conversation",
                "message_count": 0,
                "last_action": None,
            },
        )
        session["created_at"] = min(session["created_at"], row["created_at"])
        session["updated_at"] = max(session["updated_at"], row["created_at"])
        if row["role"] == "customer" and row["event_type"] == "message":
            session["message_count"] += 1
            session["title"] = str(payload.get("text") or session["title"])
        if (
            row["role"] == "assistant"
            and row["event_type"] == "response"
            and session["last_action"] is None
        ):
            session["last_action"] = payload.get("action")
    return sorted(
        sessions.values(),
        key=lambda item: item["updated_at"],
        reverse=True,
    )[:limit]


def save_conversation_context(
    state: SupportGraphState,
    *,
    database_url: str | None = None,
) -> None:
    triage = state.get("triage")
    if triage is None:
        return
    existing = load_conversation_context(
        state["principal"],
        state["conversation_id"],
        database_url=database_url,
    )
    site_ids = list(existing.get("active_site_ids") or ())
    if triage.site_ids:
        site_ids = list(triage.site_ids)
    elif not triage.site_ids and state.get("selected_site_ids"):
        site_ids = list(state["selected_site_ids"])
    missing_scope = list(triage.missing_scope)
    action = state.get("validated_action")
    previous_draft = existing.get("approval_draft") or {}
    current_draft = (
        triage.approval_draft.model_dump(mode="json")
        if triage.approval_draft
        else {}
    )
    approval_draft = {
        **previous_draft,
        **{
            key: value
            for key, value in current_draft.items()
            if value not in (None, (), [], "")
        },
    }
    attempt_signature = tuple(sorted(missing_scope))
    previous_signature = tuple(
        sorted(existing.get("clarification_signature") or [])
    )
    if action == "needs_info":
        attempts = (
            int(existing.get("clarification_attempts") or 0) + 1
            if attempt_signature == previous_signature
            else 1
        )
    else:
        attempts = 0
    diagnostics = state.get("diagnostics")
    diagnostic_tools = {
        "get_site_status",
        "get_bgp_status",
        "get_ipsec_status",
        "get_link_quality",
        "get_client_diagnostics",
        "get_events",
    }
    investigation_tools = [
        result
        for result in state.get("tool_results", [])
        if result.get("tool_name") in diagnostic_tools
    ]
    investigation_refs = [
        reference.model_dump(mode="json")
        for reference in state.get("evidence_refs", [])
        if reference.tool_name in diagnostic_tools
    ]
    prior_investigation = existing.get("investigation_evidence") or {}
    investigation_evidence = {
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "diagnostics": (
            diagnostics.model_dump(mode="json")
            if diagnostics is not None
            else prior_investigation.get("diagnostics")
        ),
        "tool_results": (
            investigation_tools
            if investigation_tools
            else prior_investigation.get("tool_results", [])
        ),
        "evidence_refs": (
            investigation_refs
            if investigation_refs
            else prior_investigation.get("evidence_refs", [])
        ),
    }
    context = {
        **existing,
        "active_site_ids": site_ids,
        "issue_summary": (
            triage.issue_summary or existing.get("issue_summary")
        ),
        "customer_goal": (
            triage.customer_goal or existing.get("customer_goal")
        ),
        "retrieval_query": (
            triage.retrieval_query or existing.get("retrieval_query")
        ),
        "observed_symptoms": (
            list(triage.observed_symptoms)
            if triage.observed_symptoms
            else existing.get("observed_symptoms", [])
        ),
        "human_help_requested": triage.human_help_requested,
        "customer_reported_resolution": triage.customer_reported_resolution,
        "topic_changed": triage.topic_changed,
        "intent": triage.intent.value,
        "product_area": triage.product_area
        or existing.get("product_area"),
        "priority": triage.priority or existing.get("priority"),
        "missing_scope": missing_scope,
        "clarification_signature": list(attempt_signature),
        "clarification_attempts": attempts,
        "last_follow_up_question": (
            state["resolution"].follow_up_question
            if state.get("resolution") is not None
            else None
        ),
        "last_route": triage.route.value,
        "last_action": action,
        "active_ticket_id": (
            (state.get("action_result") or {}).get("ticket_id")
            or existing.get("active_ticket_id")
        ),
        "investigation_evidence": investigation_evidence,
        "approval_draft": approval_draft or None,
        "pending_approval": {
            "approval_id": state["approval_id"],
            "status": state["approval_status"],
        }
        if state.get("approval_id") and state.get("approval_status") == "pending"
        else existing.get("pending_approval"),
        "last_answer": state.get("final_response"),
        "last_turn_id": state["turn_id"],
    }
    now = datetime.now(timezone.utc)
    statement = postgres_insert(CONVERSATION_CONTEXT).values(
        conversation_id=state["conversation_id"],
        account_id=state["principal"].account_id,
        current_turn_id=state["turn_id"],
        context=context,
        created_at=now,
        updated_at=now,
    )
    with _engine(database_url).begin() as connection:
        connection.execute(
            statement.on_conflict_do_update(
                index_elements=[
                    CONVERSATION_CONTEXT.c.conversation_id,
                    CONVERSATION_CONTEXT.c.account_id,
                ],
                set_={
                    "current_turn_id": state["turn_id"],
                    "context": statement.excluded.context,
                    "updated_at": now,
                },
            )
        )


def _site_options(state: SupportGraphState) -> list[dict[str, Any]]:
    for result in state.get("tool_results", []):
        if result.get("tool_name") != "list_sites":
            continue
        return [
            {
                "site_id": site.get("site_id"),
                "name": site.get("name"),
            }
            for site in result.get("data", {}).get("sites", [])
            if site.get("site_id")
        ]
    return []


def list_conversation_events(
    principal: Principal,
    conversation_id: str,
    *,
    limit: int = 200,
    database_url: str | None = None,
) -> list[dict[str, Any]]:
    if principal.trust is not PrincipalTrust.AUTHENTICATED:
        raise PermissionError("authenticated principal required")
    if not 1 <= limit <= 500:
        raise ValueError("limit must be between 1 and 500")
    initialize_conversation_schema(database_url)
    statement = (
        select(CONVERSATION_EVENTS)
        .where(
            CONVERSATION_EVENTS.c.conversation_id == conversation_id,
            CONVERSATION_EVENTS.c.account_id == principal.account_id,
        )
        .order_by(CONVERSATION_EVENTS.c.created_at.asc())
        .limit(limit)
    )
    with _engine(database_url).connect() as connection:
        rows = connection.execute(statement).mappings().all()
    return [
        {
            "event_id": str(row["event_id"]),
            "conversation_id": row["conversation_id"],
            "turn_id": row["turn_id"],
            "account_id": row["account_id"],
            "role": row["role"],
            "event_type": row["event_type"],
            "safe_payload": row["safe_payload"],
            "created_at": row["created_at"].isoformat(),
        }
        for row in rows
    ]


def _engine(database_url: str | None = None):
    url = database_url or os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    return create_engine(url)
