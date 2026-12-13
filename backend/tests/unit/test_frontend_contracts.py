from frontend.api_client import ApiClient
from frontend.theme import TOKENS
from frontend.components.messages import _display_citations
from frontend.views.escalation_board import (
    _action_summary,
    _approve_button_label,
    _completed_decision,
    _editable_keys,
    _recommendation_sections,
)
from backend.app.agents.models import ApprovalActionType
from backend.app.agents.review import _decision_guidance, _recommendation_sources
from streamlit.testing.v1 import AppTest


def test_cato_visual_tokens_are_defined() -> None:
    assert TOKENS["navy"] == "#081B2D"
    assert TOKENS["canvas"] == "#F5F7FA"
    assert TOKENS["primary"] == "#1677FF"
    assert set(TOKENS) >= {"success", "warning", "danger", "muted"}


def test_verified_source_count_deduplicates_article_sections() -> None:
    citations = _display_citations([
        {"source_type": "public_kb", "source_id": "article", "section": "Overview"},
        {"source_type": "public_kb", "source_id": "article", "section": "Overview"},
        {"source_type": "tool", "source_id": "telemetry.json"},
        {"source_type": "public_kb", "source_id": "article", "section": "Limits"},
    ])

    assert len(citations) == 2
    assert {item["section"] for item in citations} == {"Overview", "Limits"}


def test_frontend_api_client_uses_separate_token_namespaces() -> None:
    client = ApiClient(
        customer_token="customer-token",
        reviewer_token="reviewer-token",
    )

    assert client._headers(reviewer=False) == {
        "X-Customer-Token": "customer-token"
    }
    assert client._headers(reviewer=True) == {
        "X-Reviewer-Token": "reviewer-token"
    }


def test_frontend_api_client_exposes_destructive_clear(monkeypatch) -> None:
    client = ApiClient(customer_token="customer-token")
    calls = []
    monkeypatch.setattr(
        client,
        "_request",
        lambda method, path, **kwargs: calls.append((method, path)) or {"cleared": True},
    )

    assert client.clear_chat("conversation-1") == {"cleared": True}
    assert calls == [("DELETE", "/chat/conversation-1")]


def test_frontend_api_client_lists_customer_sessions(monkeypatch) -> None:
    client = ApiClient(customer_token="customer-token")
    calls = []
    monkeypatch.setattr(
        client,
        "_request",
        lambda method, path, **kwargs: calls.append((method, path, kwargs))
        or [{"conversation_id": "customer-session"}],
    )

    sessions = client.list_chat_sessions()

    assert sessions == [{"conversation_id": "customer-session"}]
    assert calls == [("GET", "/chat/sessions", {})]


def test_frontend_api_client_clears_customer_sessions(monkeypatch) -> None:
    client = ApiClient(customer_token="customer-token")
    calls = []
    monkeypatch.setattr(
        client,
        "_request",
        lambda method, path, **kwargs: calls.append((method, path, kwargs))
        or {"cleared": True},
    )

    assert client.clear_my_sessions() == {"cleared": True}
    assert calls == [("DELETE", "/chat/sessions", {})]


def test_frontend_api_client_exposes_reviewer_scoped_demo_reset(monkeypatch) -> None:
    client = ApiClient(reviewer_token="support-token")
    calls = []
    monkeypatch.setattr(
        client,
        "_request",
        lambda method, path, **kwargs: calls.append((method, path, kwargs))
        or {"cleared": True},
    )

    assert client.reset_demo_data() == {"cleared": True}
    assert calls == [("DELETE", "/chat/reset-demo", {"reviewer": True})]


def test_frontend_api_client_searches_support_tickets(monkeypatch) -> None:
    client = ApiClient(reviewer_token="support-token")
    calls = []
    monkeypatch.setattr(
        client,
        "_request",
        lambda method, path, **kwargs: calls.append(
            (method, path, kwargs)
        ) or [{"ticket_id": "TCK-AI-TEST"}],
    )

    result = client.search_support_tickets("TCK-AI")

    assert result == [{"ticket_id": "TCK-AI-TEST"}]
    assert calls == [
        (
            "GET",
            "/tickets/search",
            {
                "reviewer": True,
                "params": {"q": "TCK-AI"},
            },
        )
    ]


def test_completed_decision_renderer_is_separate_from_pending_actions() -> None:
    source = __import__(
        "inspect"
    ).getsource(_completed_decision)

    assert "read-only" in source
    assert "Final request details" in source
    assert "st.button" not in source


def test_identity_review_uses_plain_review_fields_instead_of_raw_json() -> None:
    assert _editable_keys({
        "action_type": "identity_verification_review",
    }) == ("verification_notes", "reviewer_notes")


def test_identity_verification_review_does_not_require_reset_target() -> None:
    guidance = _decision_guidance(
        ApprovalActionType.IDENTITY_VERIFICATION_REVIEW,
        {"account_id": "ACC-1007"},
        {"requester_is_registered_admin": False},
        [{"source_type": "policy"}],
    )

    assert all("user whose MFA" not in check["label"] for check in guidance["checks"])
    assert "No MFA reset" in guidance["proposed_effect"]


def test_action_summary_renders_credit_details_without_raw_json(monkeypatch) -> None:
    rendered = []
    monkeypatch.setattr("frontend.views.escalation_board.st.write", lambda *args: rendered.append(args))
    monkeypatch.setattr("frontend.views.escalation_board.st.info", lambda *args: rendered.append(args))

    _action_summary(
        {
            "action_type": "credit_approval",
            "payload": {
                "account_id": "ACC-1011",
                "amount": 3600,
                "period": "August 2026",
                "incident_ids": ["INC-4471"],
            },
        },
        {},
    )

    assert any("**Account**" in str(item) for item in rendered)
    assert any("3600" in str(item) for item in rendered)


def test_recommendation_sources_only_include_claimed_evidence() -> None:
    resolution = {
        "claims": [{
            "evidence_refs": [{"evidence_id": "policy-1"}],
        }],
    }
    evidence = [
        {
            "evidence_id": "policy-1",
            "source_type": "policy",
            "source_id": "POL-IDV",
        },
        {
            "evidence_id": "kb-1",
            "source_type": "public_kb",
            "source_id": "unrelated-article",
        },
    ]

    assert _recommendation_sources(resolution, evidence) == [{
        "source_type": "policy",
        "source_id": "POL-IDV",
    }]


def test_agent_recommendation_is_split_into_decision_sections() -> None:
    sections = _recommendation_sections(
        "Recommended decision: Reject\n"
        "Why: Missing independent incident verification.\n"
        "Proposed reviewer action: Reject the request."
    )

    assert sections == [
        ("Recommended decision", "Reject"),
        ("Why", "Missing independent incident verification."),
        ("Proposed reviewer action", "Reject the request."),
    ]


def test_non_executable_verification_has_explicit_button_label() -> None:
    assert _approve_button_label({
        "action_type": "credit_verification_review",
    }) == "Approve verification"


def test_customer_handoff_renders_created_ticket() -> None:
    from inspect import getsource
    from frontend.components.messages import render_conversation

    source = getsource(render_conversation)
    assert 'action_result.get("ticket_id")' in source
    assert "Support ticket" in source


def test_support_reviewer_can_see_handoff_ticket(monkeypatch) -> None:
    monkeypatch.setattr(ApiClient, "list_approvals", lambda self, status: [])
    monkeypatch.setattr(
        ApiClient,
        "get_daily_operations",
        lambda self: {
            "generated_at": "2026-08-28T17:00:00+00:00",
            "clock": "frozen demo clock",
            "summary": {
                "open_tickets": 1,
                "pending_approvals": 0,
                "escalations": 0,
                "generated_tickets": 0,
            },
            "tickets_by_priority": {"P3": 1},
            "approvals_by_status": {},
            "sla_state": [],
            "ticket_queue": [{
                "ticket_id": "TCK-1",
                "priority": "P3",
                "company": "Atlas",
                "account_id": "ACC-1007",
                "site_id": "",
                "status": "open",
                "product_area": "routing",
                "subject": "BGP flapping",
                "request": "Routes are exhausted",
                "requester_email": "sam@example.com",
                "first_response_state": "within_target",
                "resolution_state": "within_target",
                "update_state": "on state change",
                "created_at": "2026-08-28T17:00:00+00:00",
            }],
        },
    )
    monkeypatch.setattr(
        ApiClient,
        "list_support_tickets",
        lambda self: [{
            "ticket_id": "TCK-AI-TEST",
            "status": "open",
            "company": "Atlas",
            "subject": "Slow performance",
            "account_id": "ACC-1007",
            "requester_email": "sam@example.com",
            "site_id": "S-1007-01",
            "priority": "P3",
            "product_area": "routing",
            "created_at": "2026-08-28T17:00:00Z",
            "request": "I need human support",
        }],
    )
    app = AppTest.from_string(
        "from frontend.views.escalation_board import render\nrender()"
    ).run()
    app.sidebar.selectbox[0].select("Support reviewer").run()

    assert not app.exception
    assert any(item.label == "Reset all demo activity" for item in app.button)
    assert any(
        item.label == "Open daily ticket report"
        for item in app.sidebar.button
    )
    assert app.radio[0].value == "Support tickets"
    assert "TCK-AI-TEST" in app.selectbox[0].value
    assert any("Slow performance" in item.value for item in app.markdown)

    app.radio[0].set_value("Approvals").run()
    assert not app.exception
    assert any("No pending approvals" in item.value for item in app.success)

    app.sidebar.button(
        key="sidebar-open-operations-report"
    ).click().run(timeout=10)
    assert app.radio[0].value == "Operations"
    assert any(
        "View ticket queue" in item.label
        for item in app.button
    )


def test_ticket_queue_export_contains_request_and_filters() -> None:
    from frontend.views.escalation_board import _ticket_csv, _ticket_rows

    tickets = [{
        "ticket_id": "TCK-1",
        "priority": "P2",
        "company": "Atlas",
        "account_id": "ACC-1007",
        "site_id": "S-1007-01",
        "status": "open",
        "product_area": "routing",
        "subject": "BGP flapping",
        "request": "Routes are exhausted",
        "requester_email": "sam@example.com",
        "first_response_state": "breached",
        "resolution_state": "within_target",
        "update_state": "scheduled",
        "created_at": "2026-08-28T17:00:00Z",
    }]

    assert _ticket_rows(tickets, "exhausted")[0]["Ticket"] == "TCK-1"
    assert _ticket_rows(tickets, "missing") == []
    csv_text = _ticket_csv(tickets)
    assert "Routes are exhausted" in csv_text
    assert "TCK-1" in csv_text


def test_daily_ticket_report_button_is_visible_for_non_support_reviewers(
    monkeypatch,
) -> None:
    monkeypatch.setattr(ApiClient, "list_approvals", lambda self, status: [])
    monkeypatch.setattr(
        ApiClient,
        "get_daily_operations",
        lambda self: {
            "generated_at": "2026-08-28T17:00:00+00:00",
            "clock": "frozen demo clock",
            "summary": {
                "open_tickets": 0,
                "pending_approvals": 0,
                "escalations": 0,
                "generated_tickets": 0,
            },
            "tickets_by_priority": {},
            "approvals_by_status": {},
            "sla_state": [],
            "ticket_queue": [],
        },
    )
    app = AppTest.from_string(
        "from frontend.views.escalation_board import render\nrender()"
    ).run()

    assert app.sidebar.selectbox[0].value == "Billing reviewer"
    assert any(
        item.label == "Open daily ticket report"
        for item in app.sidebar.button
    )

    app.sidebar.button(
        key="sidebar-open-operations-report"
    ).click().run(timeout=10)
    assert app.sidebar.selectbox[0].value == "Support reviewer"
    assert app.radio[0].value == "Operations"
