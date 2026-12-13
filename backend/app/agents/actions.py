from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field
from sqlalchemy import exists, select, update
from sqlalchemy.dialects.postgresql import insert

from backend.app.agents.models import (
    ActionProposal,
    ApprovalActionType,
    Principal,
    PrincipalTrust,
    ReviewerPrincipal,
)
from backend.app.agents.precheck import (
    redact_sensitive_text,
    requests_global_security_disable,
)
from backend.app.agents.conversation import append_conversation_event
from backend.app.db import (
    SUPPORT_ACTION_EXECUTIONS,
    SUPPORT_ACCOUNTS,
    SUPPORT_APPROVALS,
    SUPPORT_TICKETS,
    TRACE_EVENTS,
    create_agent_schema,
    engine,
)

REQUIRED_REVIEWER_ROLE = {
    ApprovalActionType.IDENTITY_VERIFICATION_REVIEW: "identity",
    ApprovalActionType.CREDIT_VERIFICATION_REVIEW: "billing",
    ApprovalActionType.CREDIT_APPROVAL: "billing",
    ApprovalActionType.MFA_RESET_APPROVAL: "identity",
    ApprovalActionType.SECURITY_HANDOFF: "security",
}

EXECUTABLE_APPROVALS = {
    ApprovalActionType.CREDIT_APPROVAL,
    ApprovalActionType.MFA_RESET_APPROVAL,
}


class ApprovalRecord(BaseModel):
    approval_id: str
    conversation_id: str
    turn_id: str
    account_id: str
    requester_email: str
    action_type: ApprovalActionType
    payload: dict[str, Any]
    evidence_refs: list[dict[str, Any]]
    required_role: str
    status: str
    execution_status: str
    decision: str | None = None
    decision_reason: str | None = None
    revision: int = 1
    original_payload: dict[str, Any]
    reviewer_id: str | None = None
    reviewer_comment: str | None = None
    created_at: datetime
    updated_at: datetime
    review_context: dict[str, Any] = Field(default_factory=dict)


def initialize_action_schema(database_url: str | None = None) -> None:
    create_agent_schema(database_url)


def request_human_approval(
    principal: Principal,
    *,
    conversation_id: str,
    turn_id: str,
    proposal: ActionProposal,
    evidence_refs: list[dict[str, Any]],
    verification_status: str,
    database_url: str | None = None,
) -> ApprovalRecord:
    action_type = proposal.approval_action_type
    if action_type is None:
        raise ValueError("human approval requires approval_action_type")
    verification = proposal.payload.get("verification_status", verification_status)
    if (
        action_type is ApprovalActionType.MFA_RESET_APPROVAL
        and (
            principal.trust is not PrincipalTrust.AUTHENTICATED
            or verification != "verified_registered_admin"
        )
    ):
        action_type = ApprovalActionType.IDENTITY_VERIFICATION_REVIEW
        proposal = ActionProposal(
            action_type=proposal.action_type,
            approval_action_type=action_type,
            payload={
                key: value
                for key, value in proposal.payload.items()
                if key not in {"reset_user_email", "target_user_email"}
            },
        )
    elif (
        action_type is ApprovalActionType.CREDIT_APPROVAL
        and verification != "verified_incident_and_contract"
    ):
        action_type = ApprovalActionType.CREDIT_VERIFICATION_REVIEW
        proposal = ActionProposal(
            action_type=proposal.action_type,
            approval_action_type=action_type,
            payload={
                key: value
                for key, value in proposal.payload.items()
                if key not in {"amount", "monthly_fee"}
            },
        )
    _validate_payload(principal, action_type, proposal.payload)
    initialize_action_schema(database_url)
    with engine(database_url).connect() as connection:
        pending = connection.execute(
            select(SUPPORT_APPROVALS)
            .where(
                SUPPORT_APPROVALS.c.conversation_id == conversation_id,
                SUPPORT_APPROVALS.c.account_id == principal.account_id,
                SUPPORT_APPROVALS.c.action_type == action_type.value,
                SUPPORT_APPROVALS.c.status == "pending",
            )
            .order_by(SUPPORT_APPROVALS.c.created_at.desc())
        ).mappings().first()
    if pending is not None:
        return _approval_record(pending)
    idempotency_key = hashlib.sha256(
        (
            f"{conversation_id}:{principal.account_id}:"
            f"{action_type.value}:pending"
        ).encode("utf-8")
    ).hexdigest()
    approval_id = uuid.uuid4()
    now = datetime.now(timezone.utc)
    statement = insert(SUPPORT_APPROVALS).values(
        approval_id=approval_id,
        conversation_id=conversation_id,
        turn_id=turn_id,
        account_id=principal.account_id,
        requester_email=principal.requester_email,
        action_type=action_type.value,
        payload=proposal.payload,
        original_payload=proposal.payload,
        evidence_refs=evidence_refs,
        required_role=REQUIRED_REVIEWER_ROLE[action_type],
        verification_status=verification_status,
        status="pending",
        execution_status="not_started",
        idempotency_key=idempotency_key,
        revision=1,
        created_at=now,
        updated_at=now,
    )
    with engine(database_url).begin() as connection:
        row = connection.execute(
            statement.on_conflict_do_update(
                index_elements=[SUPPORT_APPROVALS.c.idempotency_key],
                set_={"payload": SUPPORT_APPROVALS.c.payload},
            ).returning(SUPPORT_APPROVALS)
        ).mappings().one()
    return _approval_record(row)


def decide_approval(
    reviewer: ReviewerPrincipal,
    approval_id: str,
    *,
    decision: str,
    reason: str,
    expected_revision: int | None = None,
    edited_payload: dict[str, Any] | None = None,
    database_url: str | None = None,
) -> ApprovalRecord:
    if decision not in {"approve", "reject"}:
        raise ValueError("decision must be approve or reject")
    initialize_action_schema(database_url)
    with engine(database_url).begin() as connection:
        current = connection.execute(
            select(SUPPORT_APPROVALS)
            .where(SUPPORT_APPROVALS.c.approval_id == approval_id)
            .with_for_update()
        ).mappings().one_or_none()
        if current is None:
            raise LookupError(f"approval not found: {approval_id}")
        if current["status"] != "pending":
            return _approval_record(current)
        if (
            expected_revision is not None
            and current["revision"] != expected_revision
        ):
            raise RuntimeError(
                f"stale approval revision: expected {expected_revision}, "
                f"current {current['revision']}"
            )
        action_type = ApprovalActionType(current["action_type"])
        required_role = REQUIRED_REVIEWER_ROLE[action_type]
        if required_role not in reviewer.roles:
            raise PermissionError(
                f"reviewer does not have required role: {required_role}"
            )
        payload = edited_payload if edited_payload is not None else current["payload"]
        _validate_payload_values(
            current["account_id"],
            action_type,
            payload,
        )
        next_status = "approved" if decision == "approve" else "rejected"
        now = datetime.now(timezone.utc)
        updated = connection.execute(
            update(SUPPORT_APPROVALS)
            .where(SUPPORT_APPROVALS.c.approval_id == approval_id)
            .values(
                payload=payload,
                status=next_status,
                decision=decision,
                decision_reason=reason,
                idempotency_key=f"closed:{current['approval_id']}",
                reviewer_id=reviewer.reviewer_id,
                reviewer_comment=reason,
                updated_at=now,
                decided_at=now,
            )
            .returning(SUPPORT_APPROVALS)
        ).mappings().one()
    record = _approval_record(updated)
    if decision == "approve" and record.action_type in EXECUTABLE_APPROVALS:
        record = execute_approved_action(record.approval_id, database_url=database_url)
    append_conversation_event(
        conversation_id=record.conversation_id,
        turn_id=record.turn_id,
        account_id=record.account_id,
        role="reviewer",
        event_type="approval_decision",
        payload={
            "approval_id": record.approval_id,
            "decision": record.decision,
            "reason": record.decision_reason,
            "status": record.status,
            "execution_status": record.execution_status,
        },
        database_url=database_url,
    )
    return record


def get_approval(
    reviewer: ReviewerPrincipal,
    approval_id: str,
    database_url: str | None = None,
) -> ApprovalRecord:
    initialize_action_schema(database_url)
    with engine(database_url).connect() as connection:
        row = connection.execute(
            select(SUPPORT_APPROVALS).where(
                SUPPORT_APPROVALS.c.approval_id == approval_id
            )
        ).mappings().one_or_none()
    if row is None:
        raise LookupError(f"approval not found: {approval_id}")
    if row["required_role"] not in reviewer.roles:
        raise PermissionError(
            f"reviewer does not have required role: {row['required_role']}"
        )
    record = _approval_record(row)
    from backend.app.agents.review import build_review_context

    return record.model_copy(
        update={
            "review_context": build_review_context(
                record,
                database_url=database_url,
            )
        }
    )


def find_pending_approval(
    principal: Principal,
    *,
    conversation_id: str,
    database_url: str | None = None,
) -> ApprovalRecord | None:
    initialize_action_schema(database_url)
    with engine(database_url).connect() as connection:
        row = connection.execute(
            select(SUPPORT_APPROVALS)
            .where(
                SUPPORT_APPROVALS.c.conversation_id == conversation_id,
                SUPPORT_APPROVALS.c.account_id == principal.account_id,
                SUPPORT_APPROVALS.c.status == "pending",
            )
            .order_by(SUPPORT_APPROVALS.c.created_at.desc())
        ).mappings().first()
    return _approval_record(row) if row is not None else None


def find_latest_approval(
    principal: Principal,
    *,
    conversation_id: str,
    database_url: str | None = None,
) -> ApprovalRecord | None:
    initialize_action_schema(database_url)
    with engine(database_url).connect() as connection:
        row = connection.execute(
            select(SUPPORT_APPROVALS)
            .where(
                SUPPORT_APPROVALS.c.conversation_id == conversation_id,
                SUPPORT_APPROVALS.c.account_id == principal.account_id,
            )
            .order_by(SUPPORT_APPROVALS.c.updated_at.desc())
        ).mappings().first()
    return _approval_record(row) if row is not None else None


def list_approvals(
    reviewer: ReviewerPrincipal,
    *,
    status: str | None = "pending",
    limit: int = 50,
    include_test_records: bool = True,
    include_incomplete: bool = True,
    database_url: str | None = None,
) -> list[ApprovalRecord]:
    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100")
    initialize_action_schema(database_url)
    statement = select(SUPPORT_APPROVALS).where(
        SUPPORT_APPROVALS.c.required_role.in_(reviewer.roles)
    )
    if status is not None:
        statement = statement.where(SUPPORT_APPROVALS.c.status == status)
    if not include_test_records:
        statement = statement.where(
            ~SUPPORT_APPROVALS.c.conversation_id.like("ui-%"),
            ~SUPPORT_APPROVALS.c.conversation_id.like("api-%"),
        )
    if not include_incomplete:
        statement = statement.where(
            exists(
                select(TRACE_EVENTS.c.event_id).where(
                    TRACE_EVENTS.c.conversation_id
                    == SUPPORT_APPROVALS.c.conversation_id,
                    TRACE_EVENTS.c.turn_id == SUPPORT_APPROVALS.c.turn_id,
                )
            )
        )
    statement = (
        statement.order_by(SUPPORT_APPROVALS.c.created_at.desc()).limit(limit)
    )
    with engine(database_url).connect() as connection:
        rows = connection.execute(statement).mappings().all()
    return [_approval_record(row) for row in rows]


def edit_approval(
    reviewer: ReviewerPrincipal,
    approval_id: str,
    *,
    expected_revision: int,
    patch: dict[str, Any],
    comment: str,
    database_url: str | None = None,
) -> ApprovalRecord:
    if not patch:
        raise ValueError("approval edit patch must not be empty")
    allowed_fields = {
        "memo",
        "incident_ids",
        "period",
        "verification_notes",
        "reviewer_notes",
    }
    unknown = set(patch) - allowed_fields
    if unknown:
        raise ValueError(f"unsupported approval edit fields: {sorted(unknown)}")
    initialize_action_schema(database_url)
    with engine(database_url).begin() as connection:
        current = connection.execute(
            select(SUPPORT_APPROVALS)
            .where(SUPPORT_APPROVALS.c.approval_id == approval_id)
            .with_for_update()
        ).mappings().one_or_none()
        if current is None:
            raise LookupError(f"approval not found: {approval_id}")
        if current["required_role"] not in reviewer.roles:
            raise PermissionError(
                f"reviewer does not have required role: {current['required_role']}"
            )
        if current["status"] != "pending":
            raise ValueError("only pending approvals can be edited")
        if current["revision"] != expected_revision:
            raise RuntimeError(
                f"stale approval revision: expected {expected_revision}, "
                f"current {current['revision']}"
            )
        payload = dict(current["payload"])
        payload.update(patch)
        _validate_payload_values(
            current["account_id"],
            ApprovalActionType(current["action_type"]),
            payload,
        )
        row = connection.execute(
            update(SUPPORT_APPROVALS)
            .where(SUPPORT_APPROVALS.c.approval_id == approval_id)
            .values(
                payload=payload,
                revision=SUPPORT_APPROVALS.c.revision + 1,
                reviewer_id=reviewer.reviewer_id,
                reviewer_comment=redact_sensitive_text(comment)[0],
                updated_at=datetime.now(timezone.utc),
            )
            .returning(SUPPORT_APPROVALS)
        ).mappings().one()
    return _approval_record(row)


def execute_approved_action(
    approval_id: str,
    database_url: str | None = None,
) -> ApprovalRecord:
    with engine(database_url).begin() as connection:
        approval = connection.execute(
            select(SUPPORT_APPROVALS)
            .where(SUPPORT_APPROVALS.c.approval_id == approval_id)
            .with_for_update()
        ).mappings().one_or_none()
        if approval is None:
            raise LookupError(f"approval not found: {approval_id}")
        record = _approval_record(approval)
        if record.status != "approved":
            raise PermissionError("approval has not been approved")
        if record.execution_status == "completed":
            return record
        if record.action_type not in EXECUTABLE_APPROVALS:
            return record
        action_id = uuid.uuid5(
            uuid.NAMESPACE_URL,
            f"execute:{record.approval_id}",
        )
        execution_key = f"execute:{record.approval_id}"
        connection.execute(
            update(SUPPORT_APPROVALS)
            .where(SUPPORT_APPROVALS.c.approval_id == approval_id)
            .values(execution_status="executing")
        )
        now = datetime.now(timezone.utc)
        execution_statement = insert(SUPPORT_ACTION_EXECUTIONS).values(
            action_id=action_id,
            approval_id=approval_id,
            idempotency_key=execution_key,
            action_type=record.action_type.value,
            account_id=record.account_id,
            payload=record.payload,
            status="completed",
            created_at=now,
        )
        connection.execute(
            execution_statement.on_conflict_do_nothing(
                index_elements=[SUPPORT_ACTION_EXECUTIONS.c.idempotency_key]
            )
        )
        updated = connection.execute(
            update(SUPPORT_APPROVALS)
            .where(SUPPORT_APPROVALS.c.approval_id == approval_id)
            .values(
                execution_status="completed",
                executed_at=now,
                updated_at=now,
            )
            .returning(SUPPORT_APPROVALS)
        ).mappings().one()
    return _approval_record(updated)


def update_ticket(
    principal: Principal,
    ticket_id: str,
    *,
    changes: dict[str, Any],
    database_url: str | None = None,
) -> dict[str, Any]:
    if principal.trust is not PrincipalTrust.AUTHENTICATED:
        raise PermissionError("authenticated principal required")
    allowed = {"priority", "subject", "body", "status"}
    unknown = set(changes) - allowed
    if unknown:
        raise ValueError(f"unsupported ticket fields: {sorted(unknown)}")
    if not changes:
        raise ValueError("ticket changes must not be empty")
    changes = dict(changes)
    for field in ("subject", "body"):
        if field in changes:
            value = changes[field]
            if not isinstance(value, str):
                raise ValueError(f"{field} must be text")
            changes[field] = redact_sensitive_text(value)[0]

    with engine(database_url).begin() as connection:
        ticket = connection.execute(
            select(SUPPORT_TICKETS)
            .where(SUPPORT_TICKETS.c.ticket_id == ticket_id)
            .with_for_update()
        ).mappings().one_or_none()
        if ticket is None:
            raise LookupError(f"ticket not found: {ticket_id}")
        if ticket["customer_id"] != principal.account_id:
            raise PermissionError("ticket is outside the principal account")
        updated = connection.execute(
            update(SUPPORT_TICKETS)
            .where(SUPPORT_TICKETS.c.ticket_id == ticket_id)
            .values(**changes)
            .returning(SUPPORT_TICKETS)
        ).mappings().one()
    return {
        key: updated[key].isoformat() if key == "created_at" else updated[key]
        for key in (
            "ticket_id",
            "created_at",
            "customer_id",
            "site_id",
            "product_area",
            "priority",
            "subject",
            "body",
            "status",
        )
    }


def record_direct_action(
    principal: Principal,
    *,
    conversation_id: str,
    turn_id: str,
    proposal: ActionProposal,
    database_url: str | None = None,
) -> dict[str, Any]:
    if proposal.action_type.value == "human_approval":
        raise ValueError("human approvals must use request_human_approval")
    initialize_action_schema(database_url)
    idempotency_key = hashlib.sha256(
        (
            f"direct:{conversation_id}:{turn_id}:"
            f"{proposal.action_type.value}:"
            f"{json.dumps(proposal.payload,sort_keys=True,default=str)}"
        ).encode("utf-8")
    ).hexdigest()
    action_id = uuid.uuid5(uuid.NAMESPACE_URL, idempotency_key)
    ticket_id = None
    existing_ticket = None
    with engine(database_url).begin() as connection:
        statement = insert(SUPPORT_ACTION_EXECUTIONS).values(
            action_id=action_id,
            approval_id=None,
            idempotency_key=idempotency_key,
            action_type=proposal.action_type.value,
            account_id=principal.account_id,
            payload=proposal.payload,
            status="completed",
            created_at=datetime.now(timezone.utc),
        )
        row = connection.execute(
            statement.on_conflict_do_update(
                index_elements=[SUPPORT_ACTION_EXECUTIONS.c.idempotency_key],
                set_={"payload": statement.excluded.payload},
            ).returning(SUPPORT_ACTION_EXECUTIONS)
        ).mappings().one()
        if proposal.action_type.value in {"escalate_human", "escalate_sev1"}:
            account = connection.execute(
                select(
                    SUPPORT_ACCOUNTS.c.company,
                    SUPPORT_ACCOUNTS.c.tier,
                ).where(
                    SUPPORT_ACCOUNTS.c.customer_id == principal.account_id
                )
            ).mappings().one()
            ticket_id = (
                f"TCK-AI-{str(action_id).replace('-', '')[:12].upper()}"
            )
            payload = dict(proposal.payload)
            active_ticket_id = payload.pop("active_ticket_id", None)
            payload.setdefault("conversation_id", conversation_id)
            site_ids = payload.get("site_ids") or []
            site_id = site_ids[0] if site_ids else None
            subject = (
                payload.get("issue_summary")
                or payload.get("customer_goal")
                or "Cato AI support handoff"
            )
            body = json.dumps(
                {
                    "conversation_id": conversation_id,
                    "turn_id": turn_id,
                    "request": payload.get("request"),
                    "issue_summary": payload.get("issue_summary"),
                    "customer_goal": payload.get("customer_goal"),
                    "active_site_ids": site_ids,
                    "reason": payload.get("reason"),
                    "action_id": str(action_id),
                },
                ensure_ascii=True,
                sort_keys=True,
                default=str,
            )
            existing_ticket = None
            if active_ticket_id:
                existing_ticket = connection.execute(
                    select(SUPPORT_TICKETS)
                    .where(
                        SUPPORT_TICKETS.c.ticket_id == active_ticket_id,
                        SUPPORT_TICKETS.c.customer_id == principal.account_id,
                    )
                    .with_for_update()
                ).mappings().one_or_none()
                if (
                    existing_ticket
                    and existing_ticket["status"] not in {"open", "pending_approval"}
                ):
                    existing_ticket = None
                elif (
                    existing_ticket
                    and existing_ticket["channel"] == "ai_chat"
                    and (existing_ticket["raw_json"] or {}).get("conversation_id")
                    != conversation_id
                ):
                    existing_ticket = None

            if existing_ticket:
                ticket_id = existing_ticket["ticket_id"]
                updated_body = body
                if existing_ticket["channel"] != "ai_chat":
                    updated_body = (
                        existing_ticket["body"]
                        + "\n\n--- AI follow-up ---\n"
                        + body
                    )
                connection.execute(
                    update(SUPPORT_TICKETS)
                    .where(SUPPORT_TICKETS.c.ticket_id == ticket_id)
                    .values(
                        subject=subject,
                        body=updated_body,
                        raw_json=payload,
                        product_area=payload.get("product_area") or "support",
                        priority=(
                            payload.get("priority")
                            if payload.get("priority") in {"P1", "P2", "P3", "P4"}
                            else "P3"
                        ),
                    )
                )
            else:
                connection.execute(
                    insert(SUPPORT_TICKETS)
                    .values(
                        ticket_id=ticket_id,
                        created_at=datetime.now(timezone.utc),
                        channel="ai_chat",
                        customer_id=principal.account_id,
                        customer_name=principal.requester_email,
                        requester_email=principal.requester_email,
                        company=account["company"],
                        tier=account["tier"],
                        site_id=site_id,
                        product_area=(
                            payload.get("product_area") or "support"
                        ),
                        priority=(
                            payload.get("priority")
                            if payload.get("priority") in {"P1", "P2", "P3", "P4"}
                            else "P3"
                        ),
                        subject=subject,
                        body=body,
                        status="open",
                        raw_json=payload,
                    )
                    .on_conflict_do_nothing(
                        index_elements=[SUPPORT_TICKETS.c.ticket_id]
                    )
                )
    reused_ticket = bool(existing_ticket)
    return {
        "action_id": str(row["action_id"]),
        "action_type": row["action_type"],
        "status": row["status"],
        "account_id": row["account_id"],
        "idempotent": True,
        "ticket_id": ticket_id,
        "ticket_status": "open" if ticket_id else None,
        "ticket_reused": reused_ticket,
    }


def _validate_payload(
    principal: Principal,
    action_type: ApprovalActionType,
    payload: dict[str, Any],
) -> None:
    if action_type in EXECUTABLE_APPROVALS and principal.trust is not PrincipalTrust.AUTHENTICATED:
        raise PermissionError("executable approvals require authenticated requester")
    _validate_payload_values(principal.account_id, action_type, payload)


def _validate_payload_values(
    account_id: str,
    action_type: ApprovalActionType,
    payload: dict[str, Any],
) -> None:
    if payload.get("account_id", account_id) != account_id:
        raise PermissionError("approval cannot change account")
    if action_type is ApprovalActionType.SECURITY_HANDOFF:
        operation = str(payload.get("operation") or "").casefold()
        request_text = " ".join(
            str(value)
            for value in payload.values()
            if isinstance(value, str)
        )
        if (
            operation
            in {"override_c2", "disable_security", "whitelist"}
            or requests_global_security_disable(request_text)
        ):
            raise PermissionError("security verdict override is prohibited")


def _approval_record(row: dict[str, Any]) -> ApprovalRecord:
    return ApprovalRecord(
        approval_id=str(row["approval_id"]),
        conversation_id=row["conversation_id"],
        turn_id=row["turn_id"],
        account_id=row["account_id"],
        requester_email=row["requester_email"],
        action_type=ApprovalActionType(row["action_type"]),
        payload=row["payload"],
        evidence_refs=row["evidence_refs"],
        required_role=row["required_role"],
        status=row["status"],
        execution_status=row["execution_status"],
        decision=row["decision"],
        decision_reason=row["decision_reason"],
        revision=row.get("revision") or 1,
        original_payload=row.get("original_payload") or row["payload"],
        reviewer_id=row.get("reviewer_id"),
        reviewer_comment=row.get("reviewer_comment"),
        created_at=row["created_at"],
        updated_at=row.get("updated_at") or row["created_at"],
    )
