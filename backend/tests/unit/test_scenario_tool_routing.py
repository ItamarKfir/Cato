from __future__ import annotations

from backend.app.agents.graph import AgentRuntime
from backend.app.agents.models import (
    DiagnosticTool,
    Principal,
    PrincipalTrust,
    Route,
    TriageIntent,
    TriageOutput,
)
from backend.app.config import load_config
from backend.app.agents.tools.models import ToolResult, ToolStatus


class NoModel:
    def structured(self, *args, **kwargs):
        raise AssertionError("not used by diagnostics_context")


def state_for(
    email: str,
    account: str,
    site_id: str,
    message: str,
    diagnostic_tools: tuple[DiagnosticTool, ...],
):
    principal = Principal(
        requester_email=email,
        account_id=account,
        identity_source="unit_test",
        trust=PrincipalTrust.AUTHENTICATED,
        authorized_site_ids=(site_id,),
    )
    return {
        "sanitized_message": message,
        "principal": principal,
        "triage": TriageOutput(
            intent=TriageIntent.TROUBLESHOOTING,
            account_id=account,
            site_ids=(site_id,),
            route=Route.DIAGNOSTICS,
            reason="scenario route test",
            diagnostic_tools=diagnostic_tools,
        ),
    }


def tool_names(results):
    return [result["tool_name"] for result in results]


def test_runtime_selects_real_tools_from_supplied_symptoms() -> None:
    runtime = AgentRuntime(load_config(), NoModel())
    cases = [
        (
            state_for(
                "sam.dubois@atlas-eng.com",
                "ACC-1007",
                "S-1007-01",
                "BGP hold timer expired and route prefixes flapping",
                (DiagnosticTool.GET_BGP_STATUS, DiagnosticTool.GET_EVENTS),
            ),
            {"get_bgp_status", "get_events"},
        ),
        (
            state_for(
                "omar.rossi@solsticemedia.com",
                "ACC-1008",
                "S-1008-03",
                "Internet is slow with loss and jitter",
                (DiagnosticTool.GET_LINK_QUALITY, DiagnosticTool.GET_EVENTS),
            ),
            {"get_link_quality", "get_events"},
        ),
        (
            state_for(
                "jonas.berg@bluebirdretail.com",
                "ACC-1002",
                "S-1002-03",
                "IPsec tunnel NO_PROPOSAL_CHOSEN",
                (DiagnosticTool.GET_IPSEC_STATUS, DiagnosticTool.GET_EVENTS),
            ),
            {"get_ipsec_status", "get_events"},
        ),
        (
            state_for(
                "daniel.kim@pinnaclehealth.org",
                "ACC-1009",
                "S-1009-01",
                "Socket offline after upgrade",
                (DiagnosticTool.GET_SITE_STATUS, DiagnosticTool.GET_EVENTS),
            ),
            {"get_site_status", "get_events"},
        ),
        (
            state_for(
                "ravi.tanaka@ironclad-mfg.com",
                "ACC-1004",
                "S-1004-01",
                "Anti-malware blocked C2 traffic",
                (DiagnosticTool.GET_EVENTS,),
            ),
            {"get_events"},
        ),
    ]

    for state, expected in cases:
        names = tool_names(runtime.diagnostics_context(state))
        assert expected <= set(names)


def test_runtime_collects_events_for_each_selected_site(monkeypatch) -> None:
    runtime = AgentRuntime(load_config(), NoModel())
    state = state_for(
        "priya.patel@bluebirdretail.com",
        "ACC-1002",
        "S-1002-01",
        "Both sites are down",
        (DiagnosticTool.GET_EVENTS,),
    )
    state["triage"] = state["triage"].model_copy(
        update={"site_ids": ("S-1002-01", "S-1002-02")}
    )

    calls = []

    def get_events(principal, site_id, *, event_type=None):
        calls.append((site_id, event_type))
        return type("Result", (), {
            "model_dump": lambda self, mode=None: {
                "tool_name": "get_events",
                "status": "ok",
                "data": {"site_id": site_id},
            },
        })()

    monkeypatch.setattr(runtime.telemetry, "get_events", get_events)

    results = runtime.diagnostics_context(state)

    assert calls == [("S-1002-01", None), ("S-1002-02", None)]
    assert [item["data"]["site_id"] for item in results] == [
        "S-1002-01",
        "S-1002-02",
    ]


def test_triage_context_retrieves_account_wide_incident_claim(monkeypatch) -> None:
    from backend.app.agents import graph as graph_module

    ticket = ToolResult(
        tool_name="get_ticket_history",
        status=ToolStatus.OK,
        source_ref="tickets.jsonl",
        evidence_id="incident-claim",
        data={
            "count": 1,
            "tickets": [{
                "ticket_id": "TCK-20264209",
                "body": "Claim references INC-4471.",
            }],
        },
    )
    calls = []
    monkeypatch.setattr(
        graph_module,
        "get_ticket_history",
        lambda *args, **kwargs: calls.append(kwargs) or ticket,
    )
    runtime = AgentRuntime(load_config(), NoModel())
    state = state_for(
        "nina.haddad@meridian-air.com",
        "ACC-1011",
        "S-1011-01",
        "Please verify INC-4471.",
        (),
    )

    context = runtime.triage_context(state)
    history = next(
        result
        for result in context["tool_results"]
        if result["tool_name"] == "get_ticket_history"
    )

    assert history["data"]["tickets"][0]["ticket_id"] == "TCK-20264209"
    assert "requester_email" not in calls[0]


def test_runtime_adds_tier_derived_sla_after_triage() -> None:
    runtime = AgentRuntime(load_config(), NoModel())
    state = state_for(
        "nina.haddad@meridian-air.com",
        "ACC-1011",
        "S-1011-01",
        "Submit a credit request.",
        (),
    )
    state["triage"] = state["triage"].model_copy(
        update={"priority": "P3", "product_area": "billing"}
    )

    enriched = runtime.sla_context(state)
    sla = enriched["tool_results"][-1]

    assert sla["tool_name"] == "get_sla"
    assert sla["data"]["tier"] == "Premium"
    assert sla["data"]["first_response"] == "4 business hours"
    assert any(
        reference.evidence_id == sla["evidence_id"]
        for reference in enriched["evidence_refs"]
    )
