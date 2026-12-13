from __future__ import annotations

from collections import Counter
from datetime import datetime
from typing import Any

from sqlalchemy import desc, select

from backend.app.agents.sla_clock import calculate_sla
from backend.app.config import AppConfig, load_config
from backend.app.db import (
    CONVERSATION_EVENTS,
    SUPPORT_APPROVALS,
    SUPPORT_TICKETS,
    TRACE_EVENTS,
    engine,
)


def daily_operations_report(
    as_of: datetime | None = None,
    *,
    config: AppConfig | None = None,
    database_url: str | None = None,
) -> dict[str, Any]:
    config = config or load_config()
    as_of = as_of or config.support_data.demo_now
    with engine(database_url).connect() as connection:
        ticket_rows = connection.execute(
            select(SUPPORT_TICKETS)
            .order_by(desc(SUPPORT_TICKETS.c.created_at))
        ).mappings().all()
        approval_rows = connection.execute(
            select(SUPPORT_APPROVALS)
            .order_by(desc(SUPPORT_APPROVALS.c.created_at))
        ).mappings().all()
        active_conversations = connection.execute(
            select(CONVERSATION_EVENTS.c.conversation_id).distinct()
        ).scalars().all()
        trace_errors = connection.execute(
            select(TRACE_EVENTS.c.status)
            .where(TRACE_EVENTS.c.status.in_(("error", "failed")))
        ).scalars().all()

    tickets = [dict(row) for row in ticket_rows]
    approvals = [dict(row) for row in approval_rows]
    ticket_status = Counter(row["status"] for row in tickets)
    approval_status = Counter(row["status"] for row in approvals)
    open_tickets = [
        row
        for row in tickets
        if row["status"].casefold() not in {"closed", "resolved"}
    ]
    priority = Counter(row["priority"] for row in open_tickets)
    sla_rows = [_sla_state(row, as_of, config) for row in open_tickets]
    sla_by_ticket = {row["ticket_id"]: row for row in sla_rows}
    queue = [
        _ticket_summary(row, sla_by_ticket[row["ticket_id"]])
        for row in open_tickets
    ]
    generated_tickets = [
        ticket
        for ticket in tickets
        if ticket["channel"] == "ai_chat"
        or (ticket["raw_json"] or {}).get("conversation_id")
    ]
    p1_p2_breaches = [
        ticket
        for ticket in queue
        if ticket["priority"] in {"P1", "P2"}
        and (
            ticket["first_response_breached"]
            or ticket["resolution_breached"]
            or ticket["update_breached"]
        )
    ]
    generated_at = as_of.isoformat()
    return {
        "generated_at": generated_at,
        "clock": (
            f"frozen demo clock {as_of.isoformat()} with regional business-hour "
            "SLA calculation; pass --as-of to override"
        ),
        "summary": {
            "total_tickets": len(tickets),
            "open_tickets": len(open_tickets),
            "generated_tickets": len(generated_tickets),
            "escalations": sum(row["priority"] in {"P1", "P2"} for row in open_tickets),
            "pending_approvals": approval_status.get("pending", 0),
            "active_conversations": len(active_conversations),
            "trace_errors": len(trace_errors),
            "first_response_breaches": sum(
                row["first_response_state"] == "breached"
                for row in sla_rows
            ),
            "resolution_breaches": sum(
                row["resolution_state"] == "breached"
                for row in sla_rows
            ),
        },
        "ticket_status": dict(sorted(ticket_status.items())),
        "tickets_by_priority": dict(sorted(priority.items())),
        "approvals_by_status": dict(sorted(approval_status.items())),
        "ticket_queue": queue,
        "sla_state": sla_rows,
        "p1_p2_breach_events": [
            {
                "ticket_id": ticket["ticket_id"],
                "priority": ticket["priority"],
                "account_id": ticket["account_id"],
                "qualifying_credit_event": True,
                "reason": "P1/P2 SLA breach under POL-CREDIT",
            }
            for ticket in p1_p2_breaches
        ],
        "limitations": [
            (
                "First-response timestamps and ticket transition history are not "
                "present in the supplied ticket data; missing responses are treated "
                "as overdue after the policy due time."
            ),
            (
                "The report uses the configured frozen demo clock and regional "
                "business-hour SLA implementation."
            ),
        ],
        "pending_approvals": [
            _approval_summary(row)
            for row in approvals
            if row["status"] == "pending"
        ][:20],
        "recent_decisions": [
            _approval_summary(row)
            for row in approvals
            if row["status"] in {"approved", "rejected"}
        ][:10],
    }


def render_operations_markdown(report: dict[str, Any]) -> str:
    summary = report["summary"]
    lines = [
        "# Daily Operations Report",
        "",
        f"Generated: `{report['generated_at']}`",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Total tickets | {summary['total_tickets']} |",
        f"| Open tickets | {summary['open_tickets']} |",
        f"| AI/generated tickets | {summary['generated_tickets']} |",
        f"| P1/P2 escalations | {summary['escalations']} |",
        f"| Pending approvals | {summary['pending_approvals']} |",
        f"| Active conversations | {summary['active_conversations']} |",
        f"| Trace errors | {summary['trace_errors']} |",
        f"| First-response breaches | {summary['first_response_breaches']} |",
        f"| Resolution breaches | {summary['resolution_breaches']} |",
        "",
        "## Tickets by priority",
        "",
    ]
    lines.extend(
        f"- {priority}: {count}"
        for priority, count in report["tickets_by_priority"].items()
    )
    if not report["tickets_by_priority"]:
        lines.append("- None")
    lines.extend(["", "## Open ticket queue", ""])
    if report["ticket_queue"]:
        for ticket in report["ticket_queue"]:
            lines.extend(
                [
                    f"### {ticket['ticket_id']} — {ticket['priority']} — "
                    f"{ticket['company']}",
                    "",
                    f"- Status: `{ticket['status']}`",
                    f"- Account/site: `{ticket['account_id']}` / "
                    f"`{ticket['site_id'] or 'not specified'}`",
                    f"- Product: `{ticket['product_area']}`",
                    f"- Subject: {ticket['subject']}",
                    f"- Request: {ticket['request']}",
                    f"- Created: `{ticket['created_at']}`",
                    f"- SLA: first response `{ticket['first_response_state']}`, "
                    f"resolution `{ticket['resolution_state']}`, "
                    f"update `{ticket['update_state']}`",
                    "",
                ]
            )
    else:
        lines.append("- None")
    lines.extend(["", "## Pending approvals", ""])
    pending = report["pending_approvals"]
    if pending:
        lines.extend(
            f"- `{item['approval_id']}` — {item['action_type']} — "
            f"{item['account_id']} — {item['required_role']}"
            for item in pending
        )
    else:
        lines.append("- None")
    lines.extend(["", "## SLA state", ""])
    if report["sla_state"]:
        for row in report["sla_state"]:
            lines.append(
                f"- `{row['ticket_id']}` — {row['priority']} / {row['tier']} — "
                f"first response: {row['first_response_state']}; "
                f"resolution: {row['resolution_state']}"
            )
    else:
        lines.append("- No open generated tickets")
    lines.extend(
        [
            "",
            "## Notes",
            "",
        ]
    )
    lines.extend(f"- {item}" for item in report["limitations"])
    lines.extend(
        [
            "",
            f"_Clock note: {report['clock']}_",
            "",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def _sla_state(
    row: dict[str, Any],
    as_of: datetime,
    config: AppConfig,
) -> dict[str, Any]:
    result = calculate_sla(
        config,
        account_id=row["customer_id"],
        tier=row["tier"],
        priority=row["priority"],
        product_area=row["product_area"],
        created_at=row["created_at"],
        transitions=[],
        as_of=as_of,
    )
    return {
        "ticket_id": row["ticket_id"],
        "account_id": row["customer_id"],
        "priority": row["priority"],
        "tier": row["tier"],
        "region": result.region,
        "first_response_due_at": result.first_response_due_at.isoformat(),
        "first_response_breached": result.first_response_breached,
        "first_response_state": (
            "breached" if result.first_response_breached else "within_target"
        ),
        "resolution_due_at": result.resolution_due_at.isoformat(),
        "resolution_breached": result.resolution_breached,
        "resolution_state": (
            "breached" if result.resolution_breached else "within_target"
        ),
        "next_update_due_at": (
            result.next_update_due_at.isoformat()
            if result.next_update_due_at
            else None
        ),
        "update_breached": result.update_breached,
        "update_state": (
            "breached"
            if result.update_breached
            else "scheduled"
            if result.next_update_due_at
            else "on state change"
        ),
    }


def _ticket_summary(
    row: dict[str, Any],
    sla: dict[str, Any],
) -> dict[str, Any]:
    raw = row.get("raw_json") or {}
    return {
        "ticket_id": row["ticket_id"],
        "created_at": row["created_at"].isoformat(),
        "account_id": row["customer_id"],
        "requester_email": row["requester_email"],
        "company": row["company"],
        "site_id": row["site_id"],
        "product_area": row["product_area"],
        "priority": row["priority"],
        "status": row["status"],
        "channel": row["channel"],
        "subject": row["subject"],
        "request": raw.get("request") or row["body"],
        **{
            key: value
            for key, value in sla.items()
            if key not in {"ticket_id", "account_id", "priority", "tier"}
        },
        "tier": row["tier"],
    }


def _approval_summary(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "approval_id": str(row["approval_id"]),
        "conversation_id": row["conversation_id"],
        "account_id": row["account_id"],
        "action_type": row["action_type"],
        "required_role": row["required_role"],
        "status": row["status"],
        "execution_status": row["execution_status"],
        "created_at": row["created_at"].isoformat(),
        "decision": row["decision"],
    }
