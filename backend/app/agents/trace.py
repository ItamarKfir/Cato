from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from backend.app.agents.state import SupportGraphState
from backend.app.db import TRACE_EVENTS, create_agent_schema, engine
from backend.app.agents.runner import prompt_version


class TraceRecorder:
    def __init__(self, database_url: str | None = None) -> None:
        self.database_url = database_url
        self.initialize_schema()

    def initialize_schema(self) -> None:
        create_agent_schema(self.database_url)

    def record_turn(self, state: SupportGraphState) -> list[int]:
        evidence = [
            reference.model_dump(mode="json")
            for reference in state.get("evidence_refs", [])
        ]
        events = [
            (
                "turn_started",
                "request_precheck",
                "ok",
                {
                    "sanitized_message": state["sanitized_message"],
                    "precheck_route": state.get("precheck_route"),
                    "redaction_types": list(state.get("redaction_types", ())),
                },
            )
        ]
        for invocation in state.get("model_invocations", []):
            events.append(
                (
                    "model_invocation",
                    invocation["agent_name"],
                    "ok",
                    invocation,
                )
            )
        if state.get("triage"):
            events.append(
                (
                    "agent_output",
                    "triage",
                    "ok",
                    state["triage"].model_dump(mode="json"),
                )
            )
        for tool in state.get("tool_results", []):
            events.append(
                (
                    "tool_result",
                    tool.get("tool_name", "unknown"),
                    tool.get("status", "unknown"),
                    tool,
                )
            )
        for agent in ("knowledge", "diagnostics", "resolution"):
            if state.get(agent):
                events.append(
                    (
                        "agent_output",
                        agent,
                        "ok",
                        state[agent].model_dump(mode="json"),
                    )
                )
        events.append(
            (
                "turn_finished",
                "finalize_response",
                "ok",
                {
                    "final_response": state.get("final_response"),
                    "validated_action": state.get("validated_action"),
                    "approval_id": state.get("approval_id"),
                    "approval_status": state.get("approval_status"),
                    "action_result": state.get("action_result"),
                    "errors": state.get("errors", []),
                },
            )
        )
        ids: list[int] = []
        with engine(self.database_url).begin() as connection:
            for step, (event_type, node, status, payload) in enumerate(events):
                values = {
                    "conversation_id": state["conversation_id"],
                    "turn_id": state["turn_id"],
                    "step_number": step,
                    "created_at": datetime.now(timezone.utc),
                    "event_type": event_type,
                    "node_or_tool": node,
                    "status": status,
                    "sanitized_payload": json.loads(
                        json.dumps(payload, default=str)
                    ),
                    "evidence_refs": json.loads(
                        json.dumps(evidence, default=str)
                    ),
                    "model": (
                        payload.get("model")
                        if event_type == "model_invocation"
                        else None
                    ),
                    "prompt_version": (
                        prompt_version(node)
                        if node in {
                            "triage",
                            "knowledge",
                            "diagnostics",
                            "resolution",
                        }
                        else None
                    ),
                }
                statement = insert(TRACE_EVENTS).values(**values)
                result = connection.execute(
                    statement.on_conflict_do_update(
                        index_elements=[
                            TRACE_EVENTS.c.conversation_id,
                            TRACE_EVENTS.c.turn_id,
                            TRACE_EVENTS.c.step_number,
                        ],
                        set_={
                            "sanitized_payload": statement.excluded.sanitized_payload,
                            "evidence_refs": statement.excluded.evidence_refs,
                        },
                    ).returning(TRACE_EVENTS.c.event_id)
                )
                ids.append(result.scalar_one())
        return ids

    def replay(self, conversation_id: str, turn_id: str) -> list[dict[str, Any]]:
        statement = (
            select(
                TRACE_EVENTS.c.step_number,
                TRACE_EVENTS.c.event_type,
                TRACE_EVENTS.c.node_or_tool,
                TRACE_EVENTS.c.status,
                TRACE_EVENTS.c.sanitized_payload,
                TRACE_EVENTS.c.evidence_refs,
                TRACE_EVENTS.c.created_at,
            )
            .where(
                TRACE_EVENTS.c.conversation_id == conversation_id,
                TRACE_EVENTS.c.turn_id == turn_id,
            )
            .order_by(TRACE_EVENTS.c.step_number)
        )
        with engine(self.database_url).connect() as connection:
            rows = connection.execute(statement).mappings().all()
        return [
            {
                **dict(row),
                "created_at": row["created_at"].isoformat(),
            }
            for row in rows
        ]
