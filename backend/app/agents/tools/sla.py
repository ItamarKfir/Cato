from __future__ import annotations

import hashlib

from backend.app.agents.models import Principal, PrincipalTrust
from backend.app.agents.tools.account import lookup_account
from backend.app.agents.tools.models import ToolResult, ToolStatus

SLA_TARGETS = {
    "P1": {
        "definition": "Sev-1: full outage, multi-site regional outage, security incident",
        "Premium": "15 min (24x7)",
        "Standard": "15 min (24x7)",
        "resolution": "4 hours",
        "update": "every 30 minutes",
    },
    "P2": {
        "definition": "Site down, HA failed, production tunnel down, business-critical app blocked",
        "Premium": "1 hour",
        "Standard": "4 hours",
        "resolution": "1 business day",
        "update": "every 4 business hours",
    },
    "P3": {
        "definition": "Degraded service, single-user/app issues, billing disputes",
        "Premium": "4 business hours",
        "Standard": "8 business hours",
        "resolution": "3 business days",
        "update": "on every state change",
    },
    "P4": {
        "definition": "Questions, how-to, non-urgent configuration",
        "Premium": "8 business hours",
        "Standard": "2 business days",
        "resolution": "5 business days",
        "update": "on every state change",
    },
}


def get_sla(
    principal: Principal,
    priority: str,
    product_area: str | None = None,
    database_url: str | None = None,
) -> ToolResult:
    if principal.trust is not PrincipalTrust.AUTHENTICATED:
        return ToolResult(
            tool_name="get_sla",
            status=ToolStatus.FORBIDDEN,
            error="authenticated principal required",
        )
    target = SLA_TARGETS.get(priority.upper())
    if target is None:
        return ToolResult(
            tool_name="get_sla",
            status=ToolStatus.INVALID_INPUT,
            error="priority must be P1, P2, P3, or P4",
        )
    account = lookup_account(principal, database_url=database_url)
    if account.status is not ToolStatus.OK or not isinstance(account.data, dict):
        return account.model_copy(update={"tool_name": "get_sla"})
    tier = account.data["tier"]
    first_response = target[tier]
    special_rule = None
    if priority == "P4" and product_area == "performance" and tier == "Premium":
        first_response = "8 business hours"
        special_rule = "Premium performance P4 override"
    data = {
        "priority": priority.upper(),
        "tier": tier,
        "definition": target["definition"],
        "first_response": first_response,
        "resolution_target": target["resolution"],
        "update_cadence": target["update"],
        "special_rule": special_rule,
        "policy_id": "SLA",
    }
    return ToolResult(
        tool_name="get_sla",
        status=ToolStatus.OK,
        evidence_id=hashlib.sha256(
            f"SLA:{priority}:{tier}:{product_area}".encode("utf-8")
        ).hexdigest()[:24],
        source_ref="Docs/support_agent_home_task/data/sla_policy.md",
        data=data,
    )

