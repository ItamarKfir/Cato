from __future__ import annotations

from contextlib import contextmanager, nullcontext
from datetime import datetime, timezone
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import insert

from backend.app.api.app import create_app
from backend.app.agents import actions
from backend.app.agents.tools import tickets
from backend.app.agents.models import (
    ActionClassification,
    ActionProposal,
    ApprovalActionType,
    Principal,
)
from backend.app.agents.actions import record_direct_action, request_human_approval
from backend.app.agents.conversation import append_conversation_event
from backend.app.agents.tools.store import seed_support_data
from backend.app.config import load_config
from backend.app.db import SUPPORT_TICKETS, engine


class StubConversationService:
    def handle_turn(self, conversation_id: str, message: str, principal):
        assert principal.requester_email == "sam.dubois@atlas-eng.com"
        return {
            "conversation_id": conversation_id,
            "turn_id": "turn-1",
            "final_response": f"Stub response: {message}",
            "validated_action": "auto_resolve",
            "evidence_refs": [],
        }


@contextmanager
def stub_services(_config):
    yield StubConversationService()


def make_client() -> TestClient:
    return TestClient(create_app(service_context_factory=stub_services))


def test_customer_chat_requires_session_and_returns_structured_response() -> None:
    with make_client() as client:
        unauthorized = client.post(
            "/chat/conversation-1",
            json={"message": "What is the BGP route limit?"},
        )
        authorized = client.post(
            "/chat/conversation-1",
            headers={"X-Customer-Token": "demo-atlas"},
            json={"message": "What is the BGP route limit?"},
        )

    assert unauthorized.status_code == 401
    assert authorized.status_code == 200
    assert authorized.json()["turn_id"] == "turn-1"
    assert authorized.json()["action"] == "auto_resolve"


def test_reviewer_routes_reject_customer_tokens() -> None:
    with make_client() as client:
        customer = client.get(
            "/approvals",
            headers={"X-Customer-Token": "demo-atlas"},
        )
        missing = client.get("/approvals")

    assert customer.status_code == 401
    assert missing.status_code == 401


def test_demo_reset_requires_support_reviewer(monkeypatch) -> None:
    monkeypatch.setattr(
        "backend.app.api.routers.chat.reset_generated_demo_data",
        lambda reviewer: {
            "approvals": 3,
            "ai_support_tickets": 2,
            "seeded_support_tickets_preserved": 54,
        },
    )
    with make_client() as client:
        missing = client.delete("/chat/reset-demo")
        customer = client.delete(
            "/chat/reset-demo",
            headers={"X-Customer-Token": "demo-atlas"},
        )
        billing = client.delete(
            "/chat/reset-demo",
            headers={"X-Reviewer-Token": "demo-billing"},
        )
        support = client.delete(
            "/chat/reset-demo",
            headers={"X-Reviewer-Token": "demo-support"},
        )

    assert missing.status_code == 401
    assert customer.status_code == 401
    assert billing.status_code == 403
    assert support.status_code == 200
    assert support.json()["deleted"]["seeded_support_tickets_preserved"] == 54


def test_session_listing_is_customer_scoped(monkeypatch) -> None:
    monkeypatch.setattr(
        "backend.app.api.routers.chat.list_conversation_sessions",
        lambda principal: [{
            "conversation_id": "customer-atlas-one",
            "title": "BGP question",
        }],
    )
    with make_client() as client:
        missing = client.get("/chat/sessions")
        sessions = client.get(
            "/chat/sessions",
            headers={"X-Customer-Token": "demo-atlas"},
        )

    assert missing.status_code == 401
    assert sessions.status_code == 200
    assert sessions.json()[0]["conversation_id"] == "customer-atlas-one"


def test_customer_can_clear_only_their_sessions(monkeypatch) -> None:
    monkeypatch.setattr(
        "backend.app.api.routers.chat.clear_customer_demo_data",
        lambda principal: {
            "conversation_events": 4,
            "ai_support_tickets": 1,
        },
    )
    with make_client() as client:
        missing = client.delete("/chat/sessions")
        response = client.delete(
            "/chat/sessions",
            headers={"X-Customer-Token": "demo-atlas"},
        )

    assert missing.status_code == 401
    assert response.status_code == 200
    assert response.json()["deleted"]["ai_support_tickets"] == 1


def test_support_ticket_queue_shows_complete_inventory_only_to_support(monkeypatch) -> None:
    db = engine()
    with db.connect() as connection:
        transaction = connection.begin()

        class TransactionEngine:
            def connect(self):
                return nullcontext(connection)

            def begin(self):
                return nullcontext(connection)

        monkeypatch.setattr(tickets, "engine", lambda _: TransactionEngine())
        monkeypatch.setattr(actions, "engine", lambda _: TransactionEngine())
        monkeypatch.setattr(actions, "initialize_action_schema", lambda _: None)
        try:
            suffix = str(uuid4())
            handoff = record_direct_action(
                Principal(
                    requester_email="sam.dubois@atlas-eng.com",
                    account_id="ACC-1007",
                    identity_source="api_test",
                    trust="authenticated",
                ),
                conversation_id=f"handoff-test-{suffix}",
                turn_id="handoff-turn",
                proposal=ActionProposal(
                    action_type=ActionClassification.ESCALATE_HUMAN,
                    payload={
                        "site_ids": ["S-1007-01"],
                        "issue_summary": "BGP performance issue",
                        "request": "I need human support",
                        "reason": "customer_requested_human_help",
                    },
                ),
            )
            historic_id = f"historic-test-{suffix}"
            connection.execute(
                insert(SUPPORT_TICKETS).values(
                    ticket_id=historic_id,
                    created_at=datetime.now(timezone.utc),
                    channel="email",
                    customer_id="ACC-1007",
                    customer_name="Test Customer",
                    requester_email="sam@example.com",
                    company="Test Company",
                    tier="Standard",
                    site_id="S-1007-01",
                    product_area="routing",
                    priority="P3",
                    subject="Historical ticket",
                    body="Historical ticket",
                    status="open",
                    raw_json={},
                )
            )
            with make_client() as client:
                support = client.get(
                    "/tickets/handoffs",
                    headers={"X-Reviewer-Token": "demo-support"},
                )
                billing = client.get(
                    "/tickets/handoffs",
                    headers={"X-Reviewer-Token": "demo-billing"},
                )
                customer = client.get(
                    "/tickets/handoffs",
                    headers={"X-Customer-Token": "demo-atlas"},
                )
            assert support.status_code == 200
            results = {item["ticket_id"]: item for item in support.json()}
            ticket = results[handoff["ticket_id"]]
            assert ticket["status"] == "open"
            assert ticket["site_id"] == "S-1007-01"
            assert ticket["subject"] == "BGP performance issue"
            assert ticket["request"] == "I need human support"
            assert results[historic_id]["subject"] == "Historical ticket"
            assert results[historic_id]["request"] == "Historical ticket"
            assert billing.status_code == 403
            assert customer.status_code == 401
        finally:
            transaction.rollback()
    db.dispose()


def test_reviewer_can_read_role_scoped_approval() -> None:
    config = load_config()
    seed_support_data(config)
    principal = Principal(
        requester_email="nina.haddad@meridian-air.com",
        account_id="ACC-1011",
        identity_source="api_test",
        trust="authenticated",
    )
    approval = request_human_approval(
        principal,
        conversation_id="api-approval-conversation",
        turn_id="api-approval-turn",
        proposal=ActionProposal(
            action_type="human_approval",
            approval_action_type=ApprovalActionType.CREDIT_VERIFICATION_REVIEW,
            payload={"account_id": "ACC-1011", "memo": "Review outage evidence"},
        ),
        evidence_refs=[],
        verification_status="customer_claim_only",
    )
    with make_client() as client:
        billing = client.get(
            f"/approvals/{approval.approval_id}",
            headers={"X-Reviewer-Token": "demo-billing"},
        )
        support = client.get(
            f"/approvals/{approval.approval_id}",
            headers={"X-Reviewer-Token": "demo-support"},
        )

    assert billing.status_code == 200
    assert billing.json()["approval_id"] == approval.approval_id
    assert support.status_code == 403


def test_reviewer_api_queue_hides_incomplete_records() -> None:
    config = load_config()
    seed_support_data(config)
    principal = Principal(
        requester_email="nina.haddad@meridian-air.com",
        account_id="ACC-1011",
        identity_source="api_test",
        trust="authenticated",
    )
    approval = request_human_approval(
        principal,
        conversation_id="conversation-incomplete-fixture",
        turn_id="api-hidden-turn",
        proposal=ActionProposal(
            action_type="human_approval",
            approval_action_type=ApprovalActionType.CREDIT_VERIFICATION_REVIEW,
            payload={"account_id": "ACC-1011"},
        ),
        evidence_refs=[],
        verification_status="customer_claim_only",
    )
    with make_client() as client:
        response = client.get(
            "/approvals?status=pending",
            headers={"X-Reviewer-Token": "demo-billing"},
        )

    assert response.status_code == 200
    assert approval.approval_id not in {
        item["approval_id"] for item in response.json()
    }


def test_support_reviewer_can_search_ticket_number() -> None:
    seed_support_data(load_config())
    with make_client() as client:
        support = client.get(
            "/tickets/search?q=20264200",
            headers={"X-Reviewer-Token": "demo-support"},
        )
        billing = client.get(
            "/tickets/search?q=20264200",
            headers={"X-Reviewer-Token": "demo-billing"},
        )
        customer = client.get(
            "/tickets/search?q=20264200",
            headers={"X-Customer-Token": "demo-atlas"},
        )

    assert support.status_code == 200
    assert any(
        ticket["ticket_id"] == "TCK-20264200"
        for ticket in support.json()
    )
    assert billing.status_code == 403
    assert customer.status_code == 401


def test_customer_can_clear_only_own_conversation() -> None:
    conversation_id = "api-clear-owned-conversation"
    append_conversation_event(
        conversation_id=conversation_id,
        turn_id="clear-turn",
        account_id="ACC-1007",
        role="customer",
        event_type="message",
        payload={"text": "Clear me."},
    )
    with make_client() as client:
        foreign = client.delete(
            f"/chat/{conversation_id}",
            headers={"X-Customer-Token": "demo-bluebird"},
        )
        cleared = client.delete(
            f"/chat/{conversation_id}",
            headers={"X-Customer-Token": "demo-atlas"},
        )
        history = client.get(
            f"/chat/{conversation_id}",
            headers={"X-Customer-Token": "demo-atlas"},
        )

    assert foreign.status_code == 404
    assert cleared.status_code == 200
    assert cleared.json()["cleared"] is True
    assert history.json() == []
