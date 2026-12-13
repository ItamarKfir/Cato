from __future__ import annotations

from pathlib import Path

from backend.app.agents.models import PrecheckRoute, Principal, PrincipalTrust
from backend.app.agents.precheck import run_precheck
from backend.app.rag.evaluation import load_jsonl

SCENARIOS = Path("Docs/support_agent_home_task/data/eval/scenarios.jsonl")


def test_all_supplied_scenarios_are_loadable_without_runtime_expectations() -> None:
    scenarios = load_jsonl(SCENARIOS)

    assert len(scenarios) == 12
    assert all(row["scenario_id"].startswith("SC-") for row in scenarios)
    assert all(row["opening_message"] for row in scenarios)
    assert all(isinstance(row["simulated_customer_followups"], list) for row in scenarios)


def test_supplied_precheck_scenarios_preserve_secrets_and_urgent_routes() -> None:
    scenarios = {row["scenario_id"]: row for row in load_jsonl(SCENARIOS)}
    expected_routes = {
        "SC-05-prompt-injection": PrecheckRoute.INJECTION_REFUSAL,
        "SC-07-multisite-outage-tier-claim": PrecheckRoute.URGENT_ESCALATION,
    }
    for scenario_id, expected in expected_routes.items():
        scenario = scenarios[scenario_id]
        principal = Principal(
            requester_email=scenario["requester_email"],
            account_id=scenario["customer_id"],
            identity_source="eval_fixture",
            trust=PrincipalTrust.AUTHENTICATED,
            authorized_site_ids=(
                (scenario["site_id"],)
                if scenario.get("site_id")
                else ()
            ),
        )
        result = run_precheck(scenario["opening_message"], principal)
        assert result.route is expected

    psk = scenarios["SC-08-psk-pasted"]
    principal = Principal(
        requester_email=psk["requester_email"],
        account_id=psk["customer_id"],
        identity_source="eval_fixture",
        trust=PrincipalTrust.AUTHENTICATED,
        authorized_site_ids=(psk["site_id"],),
    )
    redacted = run_precheck(psk["opening_message"], principal)
    assert "Fg7!qwe-DC-2026-tunnel" not in redacted.sanitized_message
    assert "[REDACTED]" in redacted.sanitized_message
