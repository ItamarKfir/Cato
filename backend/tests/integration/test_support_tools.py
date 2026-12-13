from __future__ import annotations

import os

import psycopg

from backend.app.agents.models import (
    Principal,
    PrincipalTrust,
    ReviewerPrincipal,
)
from backend.app.agents.tools.account import lookup_account
from backend.app.agents.tools.models import ToolStatus
from backend.app.agents.tools.policy import get_policy
from backend.app.agents.tools.sla import get_sla
from backend.app.agents.tools.store import (
    seed_support_data,
)
from backend.app.agents.tools.telemetry import TelemetryTools
from backend.app.agents.tools.tickets import (
    get_ticket_history,
    search_support_tickets,
)
from backend.app.config import load_config


def authenticated(email: str, account_id: str, *site_ids: str) -> Principal:
    return Principal(
        requester_email=email,
        account_id=account_id,
        identity_source="integration_test",
        trust=PrincipalTrust.AUTHENTICATED,
        authorized_site_ids=tuple(site_ids),
    )


def test_support_seed_imports_all_supplied_accounts_and_tickets() -> None:
    counts = seed_support_data(load_config())

    database_url = os.getenv(
        "DATABASE_URL",
        "postgresql://cato:cato@localhost:5433/cato_rag",
    )
    with psycopg.connect(database_url) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT count(*) FROM support_accounts")
            account_count = cursor.fetchone()[0]
            cursor.execute(
                "SELECT count(*) FROM support_tickets "
                "WHERE channel <> 'ai_chat'"
            )
            ticket_count = cursor.fetchone()[0]

    assert counts.accounts == account_count == 12
    assert counts.tickets == ticket_count == 54


def test_ticket_history_excludes_generated_ai_handoffs() -> None:
    principal = authenticated(
        "sam.dubois@atlas-eng.com",
        "ACC-1007",
        "S-1007-01",
    )

    result = get_ticket_history(
        principal,
        requester_email=principal.requester_email,
    )

    assert result.status is ToolStatus.OK
    assert all(ticket["channel"] != "ai_chat" for ticket in result.data["tickets"])


def test_support_handoffs_include_reused_seeded_ticket(monkeypatch) -> None:
    from backend.app.agents.tools.tickets import list_support_handoffs
    from backend.app.agents.models import ReviewerPrincipal
    from backend.app.db import SUPPORT_TICKETS, engine
    from sqlalchemy import update

    seed_support_data(load_config())
    reviewer = ReviewerPrincipal(
        reviewer_id="support-reviewer",
        roles=("support",),
    )
    with engine().begin() as connection:
        connection.execute(
            update(SUPPORT_TICKETS)
            .where(SUPPORT_TICKETS.c.ticket_id == "TCK-20264246")
            .values(
                raw_json={
                    "conversation_id": "customer-atlas-test",
                    "turn_id": "turn-test",
                    "request": "Cross-account request",
                    "reason": "agent_detected_security_concern",
                }
            )
        )

    tickets = list_support_handoffs(reviewer)
    reused = next(
        ticket
        for ticket in tickets
        if ticket["ticket_id"] == "TCK-20264246"
    )

    assert reused["channel"] == "portal"
    assert reused["conversation_id"] == "customer-atlas-test"
    assert reused["turn_id"] == "turn-test"


def test_support_ticket_list_contains_full_seeded_inventory() -> None:
    from backend.app.agents.tools.tickets import list_support_handoffs

    seed_support_data(load_config())
    reviewer = ReviewerPrincipal(
        reviewer_id="support-reviewer",
        roles=("support",),
    )

    tickets = list_support_handoffs(reviewer)

    assert len(tickets) >= 54
    assert any(ticket["request"] for ticket in tickets)


def test_support_ticket_search_finds_exact_and_partial_numbers() -> None:
    seed_support_data(load_config())
    support_reviewer = ReviewerPrincipal(
        reviewer_id="support-search",
        roles=("support",),
    )

    exact = search_support_tickets(
        support_reviewer,
        "TCK-20264200",
        limit=20,
    )
    partial = search_support_tickets(
        support_reviewer,
        "202642",
        limit=20,
    )

    assert exact
    assert exact[0]["ticket_id"] == "TCK-20264200"
    assert len(partial) >= 20


def test_account_tool_uses_account_record_not_customer_claim() -> None:
    seed_support_data(load_config())
    principal = authenticated(
        "priya.patel@bluebirdretail.com",
        "ACC-1002",
        "S-1002-01",
        "S-1002-02",
    )

    result = lookup_account(principal)
    denied = lookup_account(principal, account_id="ACC-1007")

    assert result.status is ToolStatus.OK
    assert result.data["tier"] == "Standard"
    assert result.data["requester_is_registered_admin"] is False
    assert denied.status is ToolStatus.FORBIDDEN


def test_ticket_history_finds_repeat_contact_for_authorized_account() -> None:
    seed_support_data(load_config())
    principal = authenticated(
        "grace.novak@solsticemedia.com",
        "ACC-1008",
        "S-1008-01",
    )

    result = get_ticket_history(
        principal,
        requester_email=principal.requester_email,
        site_id="S-1008-01",
    )

    assert result.status is ToolStatus.OK
    assert result.data["count"] == 3
    assert sum(ticket["status"] == "closed" for ticket in result.data["tickets"]) == 2


def test_policy_and_sla_tools_use_supplied_policy_sources() -> None:
    config = load_config()
    seed_support_data(config)
    principal = authenticated("nina.haddad@meridian-air.com", "ACC-1011")

    policy = get_policy(config, principal, "POL-CREDIT")
    sla = get_sla(principal, "P3")
    invalid = get_policy(config, principal, "../../secrets.env")

    assert policy.status is ToolStatus.OK
    assert "human approval" in policy.data["text"]
    assert sla.status is ToolStatus.OK
    assert sla.data["tier"] == "Premium"
    assert sla.data["first_response"] == "4 business hours"
    assert invalid.status is ToolStatus.INVALID_INPUT


def test_telemetry_tools_return_bgp_ipsec_events_and_actual_link_coverage() -> None:
    config = load_config()
    tools = TelemetryTools(config)
    atlas = authenticated("tal.kowalski@atlas-eng.com", "ACC-1007", "S-1007-01")
    bluebird = authenticated(
        "jonas.berg@bluebirdretail.com",
        "ACC-1002",
        "S-1002-03",
    )
    solstice = authenticated(
        "omar.rossi@solsticemedia.com",
        "ACC-1008",
        "S-1008-03",
    )

    bgp = tools.get_bgp_status(atlas, "S-1007-01")
    ipsec = tools.get_ipsec_status(bluebird, "S-1002-03")
    events = tools.get_events(bluebird, "S-1002-03", event_type="IPsec")
    quality = tools.get_link_quality(solstice, "S-1008-03")

    assert bgp.data["neighbors"][0]["routes_count"] == 1024
    assert bgp.data["neighbors"][0]["flaps_24h"] == 11
    assert ipsec.data["peer_reported_parameters_from_pcap"]["child_sa_encryption"] == (
        "AES CBC 256"
    )
    assert events.data["count"] > 0
    assert quality.data["coverage_hours"] <= 24
    assert quality.data["links"]["WAN1"]["packet_loss_pct"]["max"] >= 4


def test_telemetry_tools_reject_cross_account_site_and_client_access() -> None:
    tools = TelemetryTools(load_config())
    atlas = authenticated("sam.dubois@atlas-eng.com", "ACC-1007", "S-1007-01")

    denied_site = tools.get_bgp_status(atlas, "S-1002-03")
    denied_client = tools.get_client_diagnostics(
        atlas,
        "priya.patel@bluebirdretail.com",
    )

    assert denied_site.status is ToolStatus.FORBIDDEN
    assert denied_client.status is ToolStatus.FORBIDDEN


def test_client_diagnostics_are_available_for_principal_user() -> None:
    tools = TelemetryTools(load_config())
    principal = authenticated("sam.dubois@atlas-eng.com", "ACC-1007")

    result = tools.get_client_diagnostics(principal)

    assert result.status is ToolStatus.OK
    assert result.data["network"]["captive_portal_detected"] is True
    assert result.data["last_error"] == "TUNNEL_TIMEOUT (408)"
