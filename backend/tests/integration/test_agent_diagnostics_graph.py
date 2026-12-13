from __future__ import annotations

from backend.app.agents.graph import (
    AgentRuntime,
    SupportConversationService,
    build_support_graph,
)
from backend.app.agents.models import (
    ActionClassification,
    ActionProposal,
    DiagnosticsOutput,
    DiagnosticTool,
    EvidenceStatus,
    Principal,
    PrincipalTrust,
    ResolutionOutput,
    Route,
    TriageIntent,
    TriageOutput,
)
from backend.app.agents.tools.store import seed_support_data
from backend.app.config import load_config


class DiagnosticsModel:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def structured(self, agent_name, output_type, payload):
        self.calls.append(agent_name)
        outputs = {
            "triage": TriageOutput(
                intent=TriageIntent.TROUBLESHOOTING,
                account_id="ACC-1007",
                site_ids=("S-1007-01",),
                product_area="routing",
                priority="P2",
                route=Route.DIAGNOSTICS,
                reason="BGP flapping report with an identified site",
                diagnostic_tools=(
                    DiagnosticTool.GET_BGP_STATUS,
                    DiagnosticTool.GET_EVENTS,
                ),
            ),
            "diagnostics": DiagnosticsOutput(
                status=EvidenceStatus.SUFFICIENT,
                hypothesis="The BGP prefix limit is exhausted.",
            ),
            "resolution": ResolutionOutput(
                draft_response=(
                    "The BGP session reports 1024/1024 routes and 11 flaps in 24 hours."
                ),
                claims=[],
                action=ActionProposal(
                    action_type=ActionClassification.AUTO_RESOLVE
                ),
            ),
        }
        return output_type.model_validate(outputs[agent_name])


def test_real_bgp_telemetry_flows_through_graph_and_action_state() -> None:
    config = load_config()
    seed_support_data(config)
    model = DiagnosticsModel()
    runtime = AgentRuntime(config, model)
    service = SupportConversationService(build_support_graph(runtime))
    principal = Principal(
        requester_email="tal.kowalski@atlas-eng.com",
        account_id="ACC-1007",
        identity_source="integration_test",
        trust=PrincipalTrust.AUTHENTICATED,
        authorized_site_ids=("S-1007-01",),
    )

    result = service.handle_turn(
        "bgp-diagnostics-integration",
        "The BGP session at our Austin office flaps with hold timer expired.",
        principal,
    )

    tool_names = [tool["tool_name"] for tool in result["tool_results"]]
    assert "get_bgp_status" in tool_names
    assert "get_events" in tool_names
    assert "get_sla" in tool_names
    sla = next(tool for tool in result["tool_results"] if tool["tool_name"] == "get_sla")
    assert sla["source_ref"].endswith("sla_policy.md")
    assert result["diagnostics"].status is EvidenceStatus.SUFFICIENT
    assert "1024/1024" in result["final_response"]
    assert result["action_result"]["status"] == "completed"
