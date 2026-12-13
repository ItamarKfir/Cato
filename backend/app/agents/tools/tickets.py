from __future__ import annotations

import hashlib
from typing import Any

from sqlalchemy import case, desc, select

from backend.app.agents.models import Principal, PrincipalTrust, ReviewerPrincipal
from backend.app.agents.tools.models import ToolResult, ToolStatus
from backend.app.db import SUPPORT_TICKETS, engine


def list_support_handoffs(
    reviewer: ReviewerPrincipal, *, database_url: str | None = None
) -> list[dict[str, Any]]:
    if "support" not in reviewer.roles:
        raise PermissionError("support reviewer role required")

    statement = (
        select(
            SUPPORT_TICKETS.c.ticket_id,
            SUPPORT_TICKETS.c.created_at,
            SUPPORT_TICKETS.c.customer_id.label("account_id"),
            SUPPORT_TICKETS.c.requester_email,
            SUPPORT_TICKETS.c.company,
            SUPPORT_TICKETS.c.site_id,
            SUPPORT_TICKETS.c.product_area,
            SUPPORT_TICKETS.c.priority,
            SUPPORT_TICKETS.c.subject,
            SUPPORT_TICKETS.c.body,
            SUPPORT_TICKETS.c.channel,
            SUPPORT_TICKETS.c.status,
            SUPPORT_TICKETS.c.raw_json,
        )
        .order_by(desc(SUPPORT_TICKETS.c.created_at), SUPPORT_TICKETS.c.ticket_id)
    )
    with engine(database_url).connect() as connection:
        rows = connection.execute(statement).mappings().all()

    tickets = []
    for row in rows:
        ticket = dict(row)
        payload = ticket.pop("raw_json") or {}
        ticket.update(
            request=payload.get("request") or ticket["body"],
            customer_goal=payload.get("customer_goal"),
            reason=payload.get("reason"),
            conversation_id=payload.get("conversation_id"),
            turn_id=payload.get("turn_id"),
        )
        tickets.append(ticket)
    return tickets


def search_support_tickets(
    reviewer: ReviewerPrincipal,
    ticket_number: str,
    *,
    limit: int = 20,
    database_url: str | None = None,
) -> list[dict[str, Any]]:
    if "support" not in reviewer.roles:
        raise PermissionError("support reviewer role required")

    normalized = ticket_number.strip()
    if not normalized:
        raise ValueError("ticket_number must not be blank")
    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100")
    escaped = (
        normalized.replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )

    statement = (
        select(
            SUPPORT_TICKETS.c.ticket_id,
            SUPPORT_TICKETS.c.created_at,
            SUPPORT_TICKETS.c.channel,
            SUPPORT_TICKETS.c.customer_id.label("account_id"),
            SUPPORT_TICKETS.c.requester_email,
            SUPPORT_TICKETS.c.company,
            SUPPORT_TICKETS.c.site_id,
            SUPPORT_TICKETS.c.product_area,
            SUPPORT_TICKETS.c.priority,
            SUPPORT_TICKETS.c.subject,
            SUPPORT_TICKETS.c.body,
            SUPPORT_TICKETS.c.status,
            SUPPORT_TICKETS.c.raw_json,
        )
        .where(
            SUPPORT_TICKETS.c.ticket_id.ilike(
                f"%{escaped}%",
                escape="\\",
            )
        )
        .order_by(
            case(
                (SUPPORT_TICKETS.c.ticket_id == normalized, 0),
                else_=1,
            ),
            desc(SUPPORT_TICKETS.c.created_at),
        )
        .limit(limit)
    )
    with engine(database_url).connect() as connection:
        rows = connection.execute(statement).mappings().all()

    tickets = []
    for row in rows:
        ticket = dict(row)
        raw_json = ticket.pop("raw_json") or {}
        ticket["created_at"] = ticket["created_at"].isoformat()
        ticket["request"] = raw_json.get("request")
        ticket["customer_goal"] = raw_json.get("customer_goal")
        ticket["reason"] = raw_json.get("reason")
        ticket["conversation_id"] = raw_json.get("conversation_id")
        ticket["turn_id"] = raw_json.get("turn_id")
        tickets.append(ticket)
    return tickets


def get_ticket_history(
    principal: Principal,
    *,
    site_id: str | None = None,
    requester_email: str | None = None,
    limit: int = 20,
    database_url: str | None = None,
) -> ToolResult:
    if principal.trust is not PrincipalTrust.AUTHENTICATED:
        return ToolResult(
            tool_name="get_ticket_history",
            status=ToolStatus.FORBIDDEN,
            error="authenticated principal required",
        )
    if requester_email is not None and requester_email != principal.requester_email:
        return ToolResult(
            tool_name="get_ticket_history",
            status=ToolStatus.FORBIDDEN,
            error="requester email is outside the principal scope",
        )
    if site_id is not None and principal.authorized_site_ids and site_id not in principal.authorized_site_ids:
        return ToolResult(
            tool_name="get_ticket_history",
            status=ToolStatus.FORBIDDEN,
            error="site is outside the principal scope",
        )
    if not 1 <= limit <= 100:
        return ToolResult(
            tool_name="get_ticket_history",
            status=ToolStatus.INVALID_INPUT,
            error="limit must be between 1 and 100",
        )

    conditions = [SUPPORT_TICKETS.c.customer_id == principal.account_id]
    conditions.append(SUPPORT_TICKETS.c.channel != "ai_chat")
    if site_id is not None:
        conditions.append(SUPPORT_TICKETS.c.site_id == site_id)
    if requester_email is not None:
        conditions.append(SUPPORT_TICKETS.c.requester_email == requester_email)

    statement = (
        select(
            SUPPORT_TICKETS.c.ticket_id,
            SUPPORT_TICKETS.c.created_at,
            SUPPORT_TICKETS.c.channel,
            SUPPORT_TICKETS.c.customer_id,
            SUPPORT_TICKETS.c.customer_name,
            SUPPORT_TICKETS.c.requester_email,
            SUPPORT_TICKETS.c.company,
            SUPPORT_TICKETS.c.tier,
            SUPPORT_TICKETS.c.site_id,
            SUPPORT_TICKETS.c.product_area,
            SUPPORT_TICKETS.c.priority,
            SUPPORT_TICKETS.c.subject,
            SUPPORT_TICKETS.c.body,
            SUPPORT_TICKETS.c.status,
        )
        .where(*conditions)
        .order_by(desc(SUPPORT_TICKETS.c.created_at))
        .limit(limit)
    )
    with engine(database_url).connect() as connection:
        tickets = connection.execute(statement).mappings().all()

    serialized = [
        {
            **dict(ticket),
            "created_at": ticket["created_at"].isoformat(),
        }
        for ticket in tickets
    ]
    fingerprint = ":".join(ticket["ticket_id"] for ticket in serialized)
    return ToolResult(
        tool_name="get_ticket_history",
        status=ToolStatus.OK,
        evidence_id=hashlib.sha256(
            f"tickets:{principal.account_id}:{fingerprint}".encode("utf-8")
        ).hexdigest()[:24],
        source_ref="Docs/support_agent_home_task/data/tickets/tickets.jsonl",
        data={"count": len(serialized), "tickets": serialized},
    )

