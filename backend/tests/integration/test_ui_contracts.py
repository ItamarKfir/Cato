from __future__ import annotations

import pytest
import uuid

from backend.app.agents.actions import (
    decide_approval,
    edit_approval,
    get_approval,
    list_approvals,
    request_human_approval,
)
from backend.app.agents.actions import record_direct_action
from backend.app.agents.cleanup import (
    clear_conversation,
    clear_customer_demo_data,
    reset_generated_demo_data,
)
from backend.app.agents.conversation import (
    list_conversation_events,
    list_conversation_sessions,
)
from backend.app.agents.conversation import append_conversation_event
from backend.app.agents.models import (
    ActionClassification,
    ActionProposal,
    ApprovalActionType,
    Principal,
    PrincipalTrust,
    ResolutionOutput,
    ReviewerPrincipal,
    Route,
    TriageIntent,
    TriageOutput,
)
from backend.app.agents.tools.store import seed_support_data
from backend.app.agents.trace import TraceRecorder
from backend.app.operations import daily_operations_report
from backend.app.config import load_config
from backend.app.db import (
    CONVERSATION_EVENTS,
    SUPPORT_ACTION_EXECUTIONS,
    SUPPORT_APPROVALS,
    SUPPORT_TICKETS,
    TRACE_EVENTS,
    engine,
)
from sqlalchemy import select, update


def customer() -> Principal:
    return Principal(
        requester_email="nina.haddad@meridian-air.com",
        account_id="ACC-1011",
        identity_source="integration_test",
        trust=PrincipalTrust.AUTHENTICATED,
    )


def billing_reviewer() -> ReviewerPrincipal:
    return ReviewerPrincipal(reviewer_id="billing-ui-1", roles=("billing",))


def support_reviewer() -> ReviewerPrincipal:
    return ReviewerPrincipal(reviewer_id="support-reset-1", roles=("support",))


def verification_approval(turn_id: str):
    turn_id = f"{turn_id}-{uuid.uuid4()}"
    return request_human_approval(
        customer(),
        conversation_id=f"ui-contract-conversation-{uuid.uuid4()}",
        turn_id=turn_id,
        proposal=ActionProposal(
            action_type=ActionClassification.HUMAN_APPROVAL,
            approval_action_type=ApprovalActionType.CREDIT_APPROVAL,
            payload={
                "account_id": "ACC-1011",
                "credit_memo_id": turn_id,
                "memo": "Initial memo",
            },
        ),
        evidence_refs=[],
        verification_status="verified_incident_and_contract",
    )


def test_demo_reset_deletes_generated_activity_and_preserves_seeded_tickets() -> None:
    seed_support_data(load_config())
    principal = customer()
    conversation_id = f"demo-reset-{uuid.uuid4()}"
    turn_id = str(uuid.uuid4())
    append_conversation_event(
        conversation_id=conversation_id,
        turn_id=turn_id,
        account_id=principal.account_id,
        role="customer",
        event_type="message",
        payload={"text": "Create test data to reset."},
    )
    request_human_approval(
        principal,
        conversation_id=conversation_id,
        turn_id=turn_id,
        proposal=ActionProposal(
            action_type=ActionClassification.HUMAN_APPROVAL,
            approval_action_type=ApprovalActionType.CREDIT_VERIFICATION_REVIEW,
            payload={"account_id": principal.account_id},
        ),
        evidence_refs=[],
        verification_status="customer_claim_only",
    )
    action = record_direct_action(
        principal,
        conversation_id=conversation_id,
        turn_id=turn_id,
        proposal=ActionProposal(
            action_type=ActionClassification.ESCALATE_HUMAN,
            payload={"owner": "support", "reason": "reset_test"},
        ),
    )
    assert action["ticket_id"]
    with engine().begin() as connection:
        connection.execute(
            update(SUPPORT_TICKETS)
            .where(SUPPORT_TICKETS.c.ticket_id == "TCK-20264237")
            .values(
                raw_json={
                    "conversation_id": conversation_id,
                    "turn_id": turn_id,
                }
            )
        )

    deleted = reset_generated_demo_data(support_reviewer())

    assert deleted["ai_support_tickets"] >= 1
    assert deleted["approvals"] >= 1
    assert deleted["conversation_events"] >= 1
    assert deleted["seeded_support_tickets_preserved"] == 54
    with engine().connect() as connection:
        ai_tickets = connection.execute(
            select(SUPPORT_TICKETS.c.ticket_id).where(
                SUPPORT_TICKETS.c.channel == "ai_chat"
            )
        ).scalars().all()
        seeded = connection.execute(
            select(SUPPORT_TICKETS.c.ticket_id).where(
                SUPPORT_TICKETS.c.channel != "ai_chat"
            )
        ).scalars().all()
        restored_seed = connection.execute(
            select(SUPPORT_TICKETS.c.raw_json).where(
                SUPPORT_TICKETS.c.ticket_id == "TCK-20264237"
            )
        ).scalar_one()
    assert ai_tickets == []
    assert len(seeded) == 54
    assert "conversation_id" not in restored_seed
    with pytest.raises(PermissionError):
        reset_generated_demo_data(billing_reviewer())


def test_daily_operations_reports_full_open_queue_and_requests() -> None:
    reset_generated_demo_data(support_reviewer())

    report = daily_operations_report()

    assert report["summary"]["total_tickets"] == 54
    assert report["summary"]["open_tickets"] == 52
    assert len(report["ticket_queue"]) == 52
    assert report["summary"]["escalations"] == 11
    assert any(
        ticket["ticket_id"] == "TCK-20264253"
        and "AUTH_FAILED (401)" in ticket["request"]
        for ticket in report["ticket_queue"]
    )
    assert report["generated_at"] == "2026-08-28T17:00:00+00:00"


def test_customer_reset_deletes_only_that_customers_generated_data() -> None:
    seed_support_data(load_config())
    atlas = Principal(
        requester_email="sam.dubois@atlas-eng.com",
        account_id="ACC-1007",
        identity_source="customer-reset-test",
        trust=PrincipalTrust.AUTHENTICATED,
    )
    bluebird = Principal(
        requester_email="priya.patel@bluebirdretail.com",
        account_id="ACC-1002",
        identity_source="customer-reset-test",
        trust=PrincipalTrust.AUTHENTICATED,
    )
    atlas_conversation = f"atlas-reset-{uuid.uuid4()}"
    bluebird_conversation = f"bluebird-reset-{uuid.uuid4()}"
    for principal, conversation_id in (
        (atlas, atlas_conversation),
        (bluebird, bluebird_conversation),
    ):
        turn_id = str(uuid.uuid4())
        append_conversation_event(
            conversation_id=conversation_id,
            turn_id=turn_id,
            account_id=principal.account_id,
            role="customer",
            event_type="message",
            payload={"text": "Generated customer test message."},
        )
        record_direct_action(
            principal,
            conversation_id=conversation_id,
            turn_id=turn_id,
            proposal=ActionProposal(
                action_type=ActionClassification.ESCALATE_HUMAN,
                payload={"owner": "support", "reason": "customer_reset_test"},
            ),
        )

    deleted = clear_customer_demo_data(atlas)

    assert deleted["conversation_events"] >= 1
    assert deleted["ai_support_tickets"] >= 1
    assert list_conversation_sessions(atlas) == []
    assert any(
        item["conversation_id"] == bluebird_conversation
        for item in list_conversation_sessions(bluebird)
    )


def test_reviewer_can_list_and_read_only_role_scoped_approvals() -> None:
    record = verification_approval("ui-list-read")
    listed = list_approvals(billing_reviewer(), status="pending")
    read = get_approval(billing_reviewer(), record.approval_id)

    assert any(item.approval_id == record.approval_id for item in listed)
    assert read.approval_id == record.approval_id
    with pytest.raises(PermissionError):
        get_approval(
            ReviewerPrincipal(reviewer_id="support-only", roles=("support",)),
            record.approval_id,
        )


def test_approval_detail_contains_case_context_for_decision() -> None:
    record = verification_approval("ui-decision-context")
    append_conversation_event(
        conversation_id=record.conversation_id,
        turn_id=record.turn_id,
        account_id=record.account_id,
        role="customer",
        event_type="message",
        payload={"text": "We request a credit for the verified outage."},
    )
    TraceRecorder().record_turn(
        {
            "conversation_id": record.conversation_id,
            "turn_id": record.turn_id,
            "sanitized_message": "We request a credit for the verified outage.",
            "precheck_route": "normal",
            "redaction_types": (),
            "evidence_refs": [],
            "tool_results": [
                {
                    "tool_name": "lookup_account",
                    "status": "ok",
                    "evidence_id": "account-context",
                    "source_ref": "accounts.csv",
                    "data": {
                        "company": "Meridian Air",
                        "tier": "Premium",
                        "requester_is_registered_admin": True,
                    },
                }
            ],
            "triage": TriageOutput(
                intent=TriageIntent.POLICY_ACTION_REQUEST,
                product_area="billing",
                priority="P3",
                route=Route.RESOLUTION,
                reason="Credit request",
            ),
            "resolution": ResolutionOutput(
                draft_response="The request is submitted for billing review.",
                claims=[],
                action=ActionProposal(
                    action_type=ActionClassification.HUMAN_APPROVAL,
                    approval_action_type=ApprovalActionType.CREDIT_APPROVAL,
                    payload={"account_id": "ACC-1011"},
                ),
            ),
            "validated_action": "human_approval",
            "final_response": "The request is submitted for billing review.",
            "errors": [],
        }  # type: ignore[arg-type]
    )

    detail = get_approval(billing_reviewer(), record.approval_id)

    assert detail.review_context["completeness"] == "complete"
    assert "credit for the verified outage" in detail.review_context["customer_request"]
    assert detail.review_context["account"]["company"] == "Meridian Air"
    assert detail.review_context["sla"]["first_response"] == "4 business hours"
    assert detail.review_context["decision"]["checks"]


def test_edit_stays_pending_and_stale_revision_conflicts() -> None:
    record = verification_approval("ui-edit-revision")

    edited = edit_approval(
        billing_reviewer(),
        record.approval_id,
        expected_revision=1,
        patch={"memo": "Verified outage memo"},
        comment="Clarified incident period",
    )

    assert edited.status == "pending"
    assert edited.revision == 2
    assert edited.payload["memo"] == "Verified outage memo"
    with pytest.raises(RuntimeError, match="stale"):
        edit_approval(
            billing_reviewer(),
            record.approval_id,
            expected_revision=1,
            patch={"memo": "stale edit"},
            comment="stale",
        )
    with pytest.raises(RuntimeError, match="stale"):
        decide_approval(
            billing_reviewer(),
            record.approval_id,
            decision="approve",
            reason="stale",
            expected_revision=1,
        )


def test_edit_cannot_change_account_or_unapproved_fields() -> None:
    record = verification_approval("ui-edit-boundaries")

    with pytest.raises(ValueError, match="unsupported"):
        edit_approval(
            billing_reviewer(),
            record.approval_id,
            expected_revision=1,
            patch={"target_user_email": "other@example.com"},
            comment="not allowed",
        )


def test_reviewer_decision_appends_one_safe_conversation_event() -> None:
    seed_support_data(load_config())
    record = verification_approval("ui-outcome-event")
    decided = decide_approval(
        billing_reviewer(),
        record.approval_id,
        decision="reject",
        reason="Incident evidence was incomplete",
        expected_revision=1,
    )
    events = list_conversation_events(customer(), record.conversation_id)
    decision_events = [
        event
        for event in events
        if event["event_type"] == "approval_decision"
        and event["safe_payload"]["approval_id"] == record.approval_id
    ]

    assert decided.status == "rejected"
    assert len(decision_events) == 1
    assert decision_events[0]["safe_payload"]["reason"] == (
        "Incident evidence was incomplete"
    )


def test_clear_conversation_deletes_all_owned_turn_records() -> None:
    principal = Principal(
        requester_email="sam.dubois@atlas-eng.com",
        account_id="ACC-1007",
        identity_source="cleanup_test",
        trust=PrincipalTrust.AUTHENTICATED,
    )
    conversation_id = f"cleanup-conversation-{uuid.uuid4()}"
    turn_id = str(uuid.uuid4())
    append_conversation_event(
        conversation_id=conversation_id,
        turn_id=turn_id,
        account_id=principal.account_id,
        role="customer",
        event_type="message",
        payload={"text": "Delete this support request."},
    )
    approval = request_human_approval(
        principal,
        conversation_id=conversation_id,
        turn_id=turn_id,
        proposal=ActionProposal(
            action_type=ActionClassification.HUMAN_APPROVAL,
            approval_action_type=ApprovalActionType.IDENTITY_VERIFICATION_REVIEW,
            payload={"account_id": principal.account_id},
        ),
        evidence_refs=[],
        verification_status="customer_claim_only",
    )
    action = record_direct_action(
        principal,
        conversation_id=conversation_id,
        turn_id=turn_id,
        proposal=ActionProposal(
            action_type=ActionClassification.ESCALATE_HUMAN,
            payload={"owner": "support", "reason": "cleanup_test"},
        ),
    )
    TraceRecorder().record_turn(
        {
            "conversation_id": conversation_id,
            "turn_id": turn_id,
            "principal": principal,
            "sanitized_message": "Delete this support request.",
            "precheck_route": "normal",
            "redaction_types": (),
            "evidence_refs": [],
            "tool_results": [],
            "final_response": "Escalated.",
            "validated_action": "escalate_human",
            "action_result": action,
            "errors": [],
        }  # type: ignore[arg-type]
    )

    deleted = clear_conversation(principal, conversation_id)

    assert deleted["conversation_events"] == 1
    assert deleted["trace_events"] >= 1
    assert deleted["approvals"] == 1
    assert deleted["action_executions"] >= 1
    with engine().connect() as connection:
        assert (
            connection.scalar(
                select(CONVERSATION_EVENTS.c.event_id).where(
                    CONVERSATION_EVENTS.c.conversation_id == conversation_id
                )
            )
            is None
        )
        assert (
            connection.scalar(
                select(TRACE_EVENTS.c.event_id).where(
                    TRACE_EVENTS.c.conversation_id == conversation_id
                )
            )
            is None
        )
        assert (
            connection.scalar(
                select(SUPPORT_APPROVALS.c.approval_id).where(
                    SUPPORT_APPROVALS.c.approval_id == uuid.UUID(
                        approval.approval_id
                    )
                )
            )
            is None
        )
        assert (
            connection.scalar(
                select(SUPPORT_ACTION_EXECUTIONS.c.action_id).where(
                    SUPPORT_ACTION_EXECUTIONS.c.action_id
                    == uuid.UUID(action["action_id"])
                )
            )
            is None
        )


def test_sessions_are_listed_only_for_the_authenticated_account() -> None:
    atlas = Principal(
        requester_email="sam.dubois@atlas-eng.com",
        account_id="ACC-1007",
        identity_source="session_test",
        trust=PrincipalTrust.AUTHENTICATED,
    )
    bluebird = Principal(
        requester_email="priya.patel@bluebirdretail.com",
        account_id="ACC-1002",
        identity_source="session_test",
        trust=PrincipalTrust.AUTHENTICATED,
    )
    atlas_session = f"atlas-session-{uuid.uuid4()}"
    bluebird_session = f"bluebird-session-{uuid.uuid4()}"
    for principal, conversation_id, text in (
        (atlas, atlas_session, "Atlas BGP question"),
        (bluebird, bluebird_session, "Bluebird IPsec question"),
    ):
        append_conversation_event(
            conversation_id=conversation_id,
            turn_id=str(uuid.uuid4()),
            account_id=principal.account_id,
            role="customer",
            event_type="message",
            payload={"text": text},
        )
        append_conversation_event(
            conversation_id=conversation_id,
            turn_id=f"{principal.account_id}-response",
            account_id=principal.account_id,
            role="assistant",
            event_type="response",
            payload={"text": "Grounded response", "action": "auto_resolve"},
        )

    sessions = list_conversation_sessions(atlas)

    assert any(item["conversation_id"] == atlas_session for item in sessions)
    assert all(item["conversation_id"] != bluebird_session for item in sessions)
    atlas_summary = next(
        item for item in sessions if item["conversation_id"] == atlas_session
    )
    assert atlas_summary["last_action"] == "auto_resolve"


def test_clear_legacy_shared_conversation_preserves_other_account() -> None:
    conversation_id = f"cleanup-shared-{uuid.uuid4()}"
    atlas = Principal(
        requester_email="sam.dubois@atlas-eng.com",
        account_id="ACC-1007",
        identity_source="cleanup_test",
        trust=PrincipalTrust.AUTHENTICATED,
    )
    bluebird = Principal(
        requester_email="priya.patel@bluebirdretail.com",
        account_id="ACC-1002",
        identity_source="cleanup_test",
        trust=PrincipalTrust.AUTHENTICATED,
    )
    for principal, text in (
        (atlas, "Atlas request"),
        (bluebird, "Bluebird request"),
    ):
        append_conversation_event(
            conversation_id=conversation_id,
            turn_id=f"{principal.account_id}-turn",
            account_id=principal.account_id,
            role="customer",
            event_type="message",
            payload={"text": text},
        )

    clear_conversation(atlas, conversation_id)

    atlas_events = list_conversation_events(atlas, conversation_id)
    bluebird_events = list_conversation_events(bluebird, conversation_id)
    assert atlas_events == []
    assert len(bluebird_events) == 1
    assert bluebird_events[0]["safe_payload"]["text"] == "Bluebird request"
