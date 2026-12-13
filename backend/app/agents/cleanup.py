from __future__ import annotations

from uuid import UUID

from sqlalchemy import MetaData, Table, delete, func, inspect, or_, select

from backend.app.agents.checkpoint import postgres_checkpointer
from backend.app.agents.models import (
    Principal,
    PrincipalTrust,
    ReviewerPrincipal,
)
from backend.app.agents.tools.store import seed_support_data
from backend.app.config import load_config
from backend.app.db import (
    CONVERSATION_EVENTS,
    CONVERSATION_CONTEXT,
    SUPPORT_ACTION_EXECUTIONS,
    SUPPORT_APPROVALS,
    SUPPORT_TICKETS,
    TRACE_EVENTS,
    engine,
)


def reset_generated_demo_data(
    reviewer: ReviewerPrincipal,
    *,
    database_url: str | None = None,
) -> dict[str, int]:
    if "support" not in reviewer.roles:
        raise PermissionError("support reviewer role required")

    deleted = {}
    with engine(database_url).begin() as connection:
        deleted["action_executions"] = (
            connection.execute(delete(SUPPORT_ACTION_EXECUTIONS)).rowcount or 0
        )
        deleted["approvals"] = (
            connection.execute(delete(SUPPORT_APPROVALS)).rowcount or 0
        )
        deleted["trace_events"] = (
            connection.execute(delete(TRACE_EVENTS)).rowcount or 0
        )
        deleted["conversation_events"] = (
            connection.execute(delete(CONVERSATION_EVENTS)).rowcount or 0
        )
        deleted["conversation_context"] = (
            connection.execute(delete(CONVERSATION_CONTEXT)).rowcount or 0
        )
        deleted["ai_support_tickets"] = (
            connection.execute(
                delete(SUPPORT_TICKETS).where(
                    SUPPORT_TICKETS.c.channel == "ai_chat"
                )
            ).rowcount
            or 0
        )
        deleted["seeded_support_tickets_preserved"] = (
            connection.execute(
                select(func.count())
                .select_from(SUPPORT_TICKETS)
                .where(SUPPORT_TICKETS.c.channel != "ai_chat")
            ).scalar_one()
            or 0
        )

        metadata = MetaData()
        db_inspector = inspect(connection)
        for table_name in (
            "checkpoint_writes",
            "checkpoint_blobs",
            "checkpoints",
        ):
            if table_name not in db_inspector.get_table_names():
                deleted[table_name] = 0
                continue
            table = Table(table_name, metadata, autoload_with=connection)
            deleted[table_name] = (
                connection.execute(delete(table)).rowcount or 0
            )
    seed_support_data(load_config(), database_url)
    return deleted


def clear_customer_demo_data(
    principal: Principal,
    *,
    database_url: str | None = None,
) -> dict[str, int]:
    if principal.trust is not PrincipalTrust.AUTHENTICATED:
        raise PermissionError("authenticated principal required")
    with engine(database_url).connect() as connection:
        conversation_ids = {
            row
            for row in connection.execute(
                select(CONVERSATION_EVENTS.c.conversation_id)
                .where(CONVERSATION_EVENTS.c.account_id == principal.account_id)
                .distinct()
            ).scalars()
        }
        conversation_ids.update(
            connection.execute(
                select(CONVERSATION_CONTEXT.c.conversation_id)
                .where(
                    CONVERSATION_CONTEXT.c.account_id == principal.account_id
                )
            ).scalars()
        )

    deleted = {
        "action_executions": 0,
        "approvals": 0,
        "trace_events": 0,
        "conversation_events": 0,
        "conversation_context": 0,
        "ai_support_tickets": 0,
        "checkpoints": 0,
    }
    for conversation_id in conversation_ids:
        result = clear_conversation(
            principal,
            conversation_id,
            database_url=database_url,
        )
        for key, value in result.items():
            deleted[key] = deleted.get(key, 0) + value

    with engine(database_url).begin() as connection:
        deleted["ai_support_tickets"] += (
            connection.execute(
                delete(SUPPORT_TICKETS).where(
                    SUPPORT_TICKETS.c.customer_id == principal.account_id,
                    SUPPORT_TICKETS.c.channel == "ai_chat",
                )
            ).rowcount
            or 0
        )
    return deleted


def clear_conversation(
    principal: Principal,
    conversation_id: str,
    *,
    database_url: str | None = None,
) -> dict[str, int]:
    if principal.trust is not PrincipalTrust.AUTHENTICATED:
        raise PermissionError("authenticated principal required")
    normalized_id = conversation_id.strip()
    if not normalized_id:
        raise ValueError("conversation_id must not be blank")

    with engine(database_url).connect() as connection:
        event_accounts = set(
            connection.execute(
                select(CONVERSATION_EVENTS.c.account_id)
                .where(CONVERSATION_EVENTS.c.conversation_id == normalized_id)
                .distinct()
            ).scalars()
        )
        context_account = connection.execute(
            select(CONVERSATION_CONTEXT.c.account_id).where(
                CONVERSATION_CONTEXT.c.conversation_id == normalized_id
            )
        ).scalars()
        event_accounts.update(context_account)
        approval_rows = connection.execute(
            select(
                SUPPORT_APPROVALS.c.approval_id,
                SUPPORT_APPROVALS.c.account_id,
                SUPPORT_APPROVALS.c.turn_id,
            ).where(SUPPORT_APPROVALS.c.conversation_id == normalized_id)
        ).mappings().all()
        owned = principal.account_id in event_accounts or any(
            row["account_id"] == principal.account_id for row in approval_rows
        )
        if not owned:
            raise LookupError(f"conversation not found: {normalized_id}")
        all_accounts = event_accounts | {
            row["account_id"] for row in approval_rows
        }
        owned_turn_ids = set(
            connection.execute(
                select(CONVERSATION_EVENTS.c.turn_id)
                .where(
                    CONVERSATION_EVENTS.c.conversation_id == normalized_id,
                    CONVERSATION_EVENTS.c.account_id == principal.account_id,
                )
                .distinct()
            ).scalars()
        )
        owned_approval_rows = [
            row for row in approval_rows if row["account_id"] == principal.account_id
        ]
        owned_turn_ids.update(
            row["turn_id"] for row in owned_approval_rows if row.get("turn_id")
        )

        trace_payload_rows = connection.execute(
            select(
                TRACE_EVENTS.c.turn_id,
                TRACE_EVENTS.c.sanitized_payload,
            ).where(
                TRACE_EVENTS.c.conversation_id == normalized_id,
                TRACE_EVENTS.c.turn_id.in_(owned_turn_ids),
            )
        ).mappings().all()
        action_ids = _trace_action_ids(
            row["sanitized_payload"] for row in trace_payload_rows
        )

    if all_accounts == {principal.account_id}:
        with postgres_checkpointer(database_url) as checkpointer:
            checkpointer.delete_thread(normalized_id)
    else:
        _clear_owned_checkpoints(
            principal,
            normalized_id,
            database_url=database_url,
        )

    deleted = {
        "action_executions": 0,
        "approvals": 0,
        "trace_events": 0,
        "conversation_events": 0,
        "conversation_context": 0,
    }
    approval_ids = [row["approval_id"] for row in owned_approval_rows]
    with engine(database_url).begin() as connection:
        action_conditions = []
        if approval_ids:
            action_conditions.append(
                SUPPORT_ACTION_EXECUTIONS.c.approval_id.in_(approval_ids)
            )
        if action_ids:
            action_conditions.append(
                SUPPORT_ACTION_EXECUTIONS.c.action_id.in_(action_ids)
            )
        if action_conditions:
            deleted["action_executions"] = (
                connection.execute(
                    delete(SUPPORT_ACTION_EXECUTIONS).where(
                        or_(*action_conditions)
                    )
                ).rowcount
                or 0
            )
        deleted["approvals"] = (
            connection.execute(
                delete(SUPPORT_APPROVALS).where(
                    SUPPORT_APPROVALS.c.conversation_id == normalized_id,
                    SUPPORT_APPROVALS.c.account_id == principal.account_id,
                )
            ).rowcount
            or 0
        )
        deleted["trace_events"] = (
            connection.execute(
                delete(TRACE_EVENTS).where(
                    TRACE_EVENTS.c.conversation_id == normalized_id,
                    TRACE_EVENTS.c.turn_id.in_(owned_turn_ids),
                )
            ).rowcount
            or 0
        )
        deleted["conversation_events"] = (
            connection.execute(
                delete(CONVERSATION_EVENTS).where(
                    CONVERSATION_EVENTS.c.conversation_id == normalized_id,
                    CONVERSATION_EVENTS.c.account_id == principal.account_id,
                )
            ).rowcount
            or 0
        )
        deleted["conversation_context"] = (
            connection.execute(
                delete(CONVERSATION_CONTEXT).where(
                    CONVERSATION_CONTEXT.c.conversation_id == normalized_id,
                    CONVERSATION_CONTEXT.c.account_id == principal.account_id,
                )
            ).rowcount
            or 0
        )
        deleted["ai_support_tickets"] = (
            connection.execute(
                delete(SUPPORT_TICKETS).where(
                    SUPPORT_TICKETS.c.customer_id == principal.account_id,
                    SUPPORT_TICKETS.c.channel == "ai_chat",
                    SUPPORT_TICKETS.c.raw_json["conversation_id"].astext
                    == normalized_id,
                )
            ).rowcount
            or 0
        )
    return {
        "checkpoints": 1,
        **deleted,
    }


def _clear_owned_checkpoints(
    principal: Principal,
    conversation_id: str,
    *,
    database_url: str | None,
) -> None:
    with postgres_checkpointer(database_url) as checkpointer:
        tuples = list(
            checkpointer.list(
                {
                    "configurable": {
                        "thread_id": conversation_id,
                        "checkpoint_ns": "",
                    }
                }
            )
        )
    owned_ids: set[tuple[str, str]] = set()
    owned_versions: set[tuple[str, str, str]] = set()
    remaining_versions: set[tuple[str, str, str]] = set()
    for item in tuples:
        checkpoint = item.checkpoint
        configurable = item.config["configurable"]
        state_principal = checkpoint.get("channel_values", {}).get("principal")
        account_id = getattr(state_principal, "account_id", None)
        versions = checkpoint.get("channel_versions", {})
        version_refs = {
            (
                configurable.get("checkpoint_ns", ""),
                str(channel),
                str(version),
            )
            for channel, version in versions.items()
        }
        if account_id == principal.account_id:
            owned_ids.add(
                (
                    configurable.get("checkpoint_ns", ""),
                    configurable["checkpoint_id"],
                )
            )
            owned_versions.update(version_refs)
        else:
            remaining_versions.update(version_refs)

    db_engine = engine(database_url)
    metadata = MetaData()
    checkpoints = Table("checkpoints", metadata, autoload_with=db_engine)
    checkpoint_writes = Table("checkpoint_writes", metadata, autoload_with=db_engine)
    checkpoint_blobs = Table("checkpoint_blobs", metadata, autoload_with=db_engine)
    versions_to_delete = owned_versions - remaining_versions
    with db_engine.begin() as connection:
        for namespace, checkpoint_id in owned_ids:
            connection.execute(
                delete(checkpoint_writes).where(
                    checkpoint_writes.c.thread_id == conversation_id,
                    checkpoint_writes.c.checkpoint_ns == namespace,
                    checkpoint_writes.c.checkpoint_id == checkpoint_id,
                )
            )
            connection.execute(
                delete(checkpoints).where(
                    checkpoints.c.thread_id == conversation_id,
                    checkpoints.c.checkpoint_ns == namespace,
                    checkpoints.c.checkpoint_id == checkpoint_id,
                )
            )
        for namespace, channel, version in versions_to_delete:
            connection.execute(
                delete(checkpoint_blobs).where(
                    checkpoint_blobs.c.thread_id == conversation_id,
                    checkpoint_blobs.c.checkpoint_ns == namespace,
                    checkpoint_blobs.c.channel == channel,
                    checkpoint_blobs.c.version == version,
                )
            )


def _trace_action_ids(payloads) -> list[UUID]:
    action_ids: list[UUID] = []
    for payload in payloads:
        value = payload or {}
        action_result = value.get("action_result") if isinstance(value, dict) else None
        action_id = (
            action_result.get("action_id")
            if isinstance(action_result, dict)
            else None
        )
        if not action_id:
            continue
        try:
            action_ids.append(UUID(str(action_id)))
        except ValueError:
            continue
    return action_ids
