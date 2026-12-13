from __future__ import annotations

import os

from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    String,
    Table,
    Text,
    UniqueConstraint,
    Uuid,
    create_engine,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.engine import Engine

DEFAULT_DATABASE_URL = "postgresql://cato:cato@localhost:5433/cato_rag"

METADATA = MetaData()

SUPPORT_ACCOUNTS = Table(
    "support_accounts",
    METADATA,
    Column("customer_id", String, primary_key=True),
    Column("company", String, nullable=False),
    Column("tier", String, nullable=False),
    Column("email_domain", String, nullable=False),
    Column("registered_admin_contact", String, nullable=False),
)

SUPPORT_TICKETS = Table(
    "support_tickets",
    METADATA,
    Column("ticket_id", String, primary_key=True),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("channel", String, nullable=False),
    Column(
        "customer_id",
        String,
        ForeignKey("support_accounts.customer_id"),
        nullable=False,
    ),
    Column("customer_name", String, nullable=False),
    Column("requester_email", String, nullable=False),
    Column("company", String, nullable=False),
    Column("tier", String, nullable=False),
    Column("site_id", String),
    Column("product_area", String, nullable=False),
    Column("priority", String, nullable=False),
    Column("subject", Text, nullable=False),
    Column("body", Text, nullable=False),
    Column("status", String, nullable=False),
    Column("raw_json", JSONB, nullable=False),
)
Index(
    "support_tickets_account_idx",
    SUPPORT_TICKETS.c.customer_id,
    SUPPORT_TICKETS.c.created_at,
)
Index(
    "support_tickets_requester_idx",
    SUPPORT_TICKETS.c.requester_email,
    SUPPORT_TICKETS.c.created_at,
)

SUPPORT_APPROVALS = Table(
    "support_approvals",
    METADATA,
    Column("approval_id", Uuid, primary_key=True),
    Column("conversation_id", String, nullable=False),
    Column("turn_id", String, nullable=False),
    Column("account_id", String, nullable=False),
    Column("requester_email", String, nullable=False),
    Column("action_type", String, nullable=False),
    Column("payload", JSONB, nullable=False),
    Column("original_payload", JSONB, nullable=False),
    Column("evidence_refs", JSONB, nullable=False),
    Column("required_role", String, nullable=False),
    Column("verification_status", String, nullable=False),
    Column("status", String, nullable=False),
    Column("execution_status", String, nullable=False),
    Column("decision", String),
    Column("decision_reason", Text),
    Column("idempotency_key", String, nullable=False, unique=True),
    Column("revision", Integer, nullable=False, server_default="1"),
    Column("reviewer_id", String),
    Column("reviewer_comment", Text),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("updated_at", DateTime(timezone=True), nullable=False),
    Column("decided_at", DateTime(timezone=True)),
    Column("executed_at", DateTime(timezone=True)),
)
Index(
    "support_approvals_conversation_idx",
    SUPPORT_APPROVALS.c.conversation_id,
    SUPPORT_APPROVALS.c.created_at,
)

SUPPORT_ACTION_EXECUTIONS = Table(
    "support_action_executions",
    METADATA,
    Column("action_id", Uuid, primary_key=True),
    Column(
        "approval_id",
        Uuid,
        ForeignKey("support_approvals.approval_id"),
    ),
    Column("idempotency_key", String, nullable=False, unique=True),
    Column("action_type", String, nullable=False),
    Column("account_id", String, nullable=False),
    Column("payload", JSONB, nullable=False),
    Column("status", String, nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
)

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

CONVERSATION_CONTEXT = Table(
    "conversation_context",
    METADATA,
    Column("conversation_id", String, primary_key=True),
    Column("account_id", String, primary_key=True),
    Column("current_turn_id", String, nullable=False),
    Column("context", JSONB, nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("updated_at", DateTime(timezone=True), nullable=False),
)

TRACE_EVENTS = Table(
    "trace_events",
    METADATA,
    Column("event_id", BigInteger, primary_key=True, autoincrement=True),
    Column("conversation_id", String, nullable=False),
    Column("turn_id", String, nullable=False),
    Column("step_number", Integer, nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("event_type", String, nullable=False),
    Column("node_or_tool", String, nullable=False),
    Column("status", String, nullable=False),
    Column("sanitized_payload", JSONB, nullable=False),
    Column("evidence_refs", JSONB, nullable=False),
    Column("model", String),
    Column("prompt_version", String),
    UniqueConstraint(
        "conversation_id",
        "turn_id",
        "step_number",
        name="trace_events_turn_step_unique",
    ),
)


def database_url(value: str | None = None) -> str:
    url = value or os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


def engine(value: str | None = None) -> Engine:
    return create_engine(database_url(value))


def create_agent_schema(value: str | None = None) -> None:
    METADATA.create_all(engine(value))
