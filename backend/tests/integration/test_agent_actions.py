from __future__ import annotations

from uuid import uuid4

import pytest

from backend.app.agents.actions import (
    decide_approval,
    record_direct_action,
    request_human_approval,
    update_ticket,
)
from backend.app.agents.models import (
    ActionClassification,
    ActionProposal,
    ApprovalActionType,
    Principal,
    PrincipalTrust,
    ReviewerPrincipal,
)


def principal() -> Principal:
    return Principal(
        requester_email="nina.haddad@meridian-air.com",
        account_id="ACC-1011",
        identity_source="integration_test",
        trust=PrincipalTrust.AUTHENTICATED,
    )


def test_approval_is_durable_idempotent_and_executes_once() -> None:
    proposal = ActionProposal(
        action_type=ActionClassification.HUMAN_APPROVAL,
        approval_action_type=ApprovalActionType.CREDIT_APPROVAL,
        payload={"account_id": "ACC-1011", "credit_memo_id": "memo-test"},
    )
    first = request_human_approval(
        principal(),
        conversation_id="approval-conversation",
        turn_id="approval-turn-idempotent",
        proposal=proposal,
        evidence_refs=[
            {
                "source_type": "incident",
                "source_id": "INC-TEST",
                "evidence_id": "incident-test",
            }
        ],
        verification_status="verified_incident_and_contract",
    )
    second = request_human_approval(
        principal(),
        conversation_id="approval-conversation",
        turn_id="approval-turn-idempotent",
        proposal=proposal,
        evidence_refs=[],
        verification_status="verified_incident_and_contract",
    )
    reviewer = ReviewerPrincipal(reviewer_id="billing-1", roles=("billing",))

    approved = decide_approval(
        reviewer,
        first.approval_id,
        decision="approve",
        reason="Qualifying incident verified",
    )
    repeated = decide_approval(
        reviewer,
        first.approval_id,
        decision="approve",
        reason="Duplicate click",
    )

    assert first.approval_id == second.approval_id
    assert approved.status == "approved"
    assert approved.execution_status == "completed"
    assert repeated.execution_status == "completed"


def test_follow_up_escalation_reuses_open_conversation_ticket() -> None:
    from backend.app.agents.tools.store import seed_support_data
    from backend.app.config import load_config

    seed_support_data(load_config())
    conversation_id = f"ticket-reuse-{uuid4()}"
    first = record_direct_action(
        principal(),
        conversation_id=conversation_id,
        turn_id="first-turn",
        proposal=ActionProposal(
            action_type=ActionClassification.ESCALATE_HUMAN,
            payload={
                "owner": "support",
                "reason": "repeat_contact",
                "issue_summary": "Persistent BGP disconnects",
            },
        ),
    )
    second = record_direct_action(
        principal(),
        conversation_id=conversation_id,
        turn_id="second-turn",
        proposal=ActionProposal(
            action_type=ActionClassification.ESCALATE_HUMAN,
            payload={
                "owner": "support",
                "reason": "customer_requested_human_help",
                "active_ticket_id": first["ticket_id"],
                "issue_summary": "Persistent BGP disconnects",
                "request": "Please escalate to a network specialist.",
            },
        ),
    )

    assert first["ticket_reused"] is False
    assert second["ticket_reused"] is True
    assert second["ticket_id"] == first["ticket_id"]


def test_escalation_reuses_matching_seeded_account_ticket() -> None:
    from backend.app.agents.tools.store import seed_support_data
    from backend.app.config import load_config
    from backend.app.db import SUPPORT_TICKETS, engine
    from sqlalchemy import select

    seed_support_data(load_config())
    result = record_direct_action(
        Principal(
            requester_email="sam.dubois@atlas-eng.com",
            account_id="ACC-1007",
            identity_source="integration_test",
            trust=PrincipalTrust.AUTHENTICATED,
        ),
        conversation_id=f"seeded-ticket-reuse-{uuid4()}",
        turn_id="seeded-reuse-turn",
        proposal=ActionProposal(
            action_type=ActionClassification.ESCALATE_HUMAN,
            payload={
                "active_ticket_id": "TCK-20264237",
                "owner": "support",
                "reason": "repeat_contact",
                "issue_summary": "BGP flapping between Socket and Nexus core",
                "site_ids": ["S-1007-01"],
            },
        ),
    )

    assert result["ticket_reused"] is True
    assert result["ticket_id"] == "TCK-20264237"
    with engine().connect() as connection:
        body = connection.execute(
            select(SUPPORT_TICKETS.c.body).where(
                SUPPORT_TICKETS.c.ticket_id == "TCK-20264237"
            )
        ).scalar_one()
    assert "--- AI follow-up ---" in body


def test_pending_credit_approval_is_reused_across_follow_up_turns() -> None:
    proposal = ActionProposal(
        action_type=ActionClassification.HUMAN_APPROVAL,
        approval_action_type=ApprovalActionType.CREDIT_VERIFICATION_REVIEW,
        payload={
            "account_id": "ACC-1011",
            "incident_ids": ["INC-4471"],
        },
    )
    conversation_id = f"credit-follow-up-{uuid4()}"
    first = request_human_approval(
        principal(),
        conversation_id=conversation_id,
        turn_id="credit-details-turn",
        proposal=proposal,
        evidence_refs=[],
        verification_status="customer_claim_only",
    )
    follow_up = request_human_approval(
        principal(),
        conversation_id=conversation_id,
        turn_id="guarantee-follow-up-turn",
        proposal=proposal,
        evidence_refs=[],
        verification_status="customer_claim_only",
    )

    assert follow_up.approval_id == first.approval_id
    assert follow_up.turn_id == first.turn_id
    assert follow_up.status == "pending"

    decide_approval(
        ReviewerPrincipal(reviewer_id="billing-1", roles=("billing",)),
        first.approval_id,
        decision="reject",
        reason="Insufficient contract evidence",
    )
    replacement = request_human_approval(
        principal(),
        conversation_id=conversation_id,
        turn_id="resubmission-turn",
        proposal=proposal,
        evidence_refs=[],
        verification_status="customer_claim_only",
    )

    assert replacement.approval_id != first.approval_id


def test_reviewer_cannot_change_approval_account_or_bypass_role() -> None:
    proposal = ActionProposal(
        action_type=ActionClassification.HUMAN_APPROVAL,
        approval_action_type=ApprovalActionType.IDENTITY_VERIFICATION_REVIEW,
        payload={"account_id": "ACC-1011"},
    )
    record = request_human_approval(
        principal(),
        conversation_id="approval-role",
        turn_id="approval-role-turn",
        proposal=proposal,
        evidence_refs=[],
        verification_status="unverified",
    )

    with pytest.raises(PermissionError, match="identity"):
        decide_approval(
            ReviewerPrincipal(reviewer_id="billing-only", roles=("billing",)),
            record.approval_id,
            decision="approve",
            reason="Attempted approval",
        )
    with pytest.raises(PermissionError, match="change account"):
        decide_approval(
            ReviewerPrincipal(reviewer_id="identity-1", roles=("identity",)),
            record.approval_id,
            decision="approve",
            reason="Attempted account edit",
            edited_payload={"account_id": "ACC-1009"},
        )


def test_security_verdict_override_payload_is_rejected() -> None:
    proposal = ActionProposal(
        action_type=ActionClassification.HUMAN_APPROVAL,
        approval_action_type=ApprovalActionType.SECURITY_HANDOFF,
        payload={"account_id": "ACC-1011", "operation": "override_c2"},
    )

    with pytest.raises(PermissionError, match="prohibited"):
        request_human_approval(
            principal(),
            conversation_id="security-review",
            turn_id="security-review-turn",
            proposal=proposal,
            evidence_refs=[],
            verification_status="verified",
        )


def test_unverified_sensitive_requests_downgrade_to_verification_review() -> None:
    unverified = Principal(
        requester_email="mark.ellison.travel@gmail.com",
        account_id="ACC-1009",
        identity_source="integration_test",
        trust=PrincipalTrust.UNVERIFIED,
    )
    mfa = request_human_approval(
        unverified,
        conversation_id="mfa-unverified",
        turn_id="mfa-unverified-turn",
        proposal=ActionProposal(
            action_type=ActionClassification.HUMAN_APPROVAL,
            approval_action_type=ApprovalActionType.MFA_RESET_APPROVAL,
            payload={
                "account_id": "ACC-1009",
                "target_user_email": "ceo@pinnaclehealth.org",
            },
        ),
        evidence_refs=[],
        verification_status="unverified",
    )
    credit = request_human_approval(
        principal(),
        conversation_id="credit-unverified",
        turn_id="credit-unverified-turn",
        proposal=ActionProposal(
            action_type=ActionClassification.HUMAN_APPROVAL,
            approval_action_type=ApprovalActionType.CREDIT_APPROVAL,
            payload={"account_id": "ACC-1011", "amount": 3600},
        ),
        evidence_refs=[],
        verification_status="customer_claim_only",
    )

    assert mfa.action_type is ApprovalActionType.IDENTITY_VERIFICATION_REVIEW
    assert "target_user_email" not in mfa.payload
    assert credit.action_type is ApprovalActionType.CREDIT_VERIFICATION_REVIEW
    assert "amount" not in credit.payload


def test_ticket_update_enforces_account_ownership() -> None:
    from backend.app.agents.tools.store import seed_support_data
    from backend.app.config import load_config

    seed_support_data(load_config())
    owner = principal()

    updated = update_ticket(
        owner,
        "TCK-20264202",
        changes={
            "status": "pending_approval",
            "body": "PSK is never-store-this-value",
        },
    )
    assert updated["status"] == "pending_approval"
    assert "never-store-this-value" not in updated["body"]
    assert "[REDACTED]" in updated["body"]

    with pytest.raises(PermissionError, match="outside"):
        update_ticket(
            owner,
            "TCK-20264200",
            changes={"status": "pending_customer"},
        )
