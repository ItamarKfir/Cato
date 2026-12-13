from __future__ import annotations

import hashlib
from pathlib import Path

from backend.app.agents.models import Principal, PrincipalTrust
from backend.app.agents.tools.models import ToolResult, ToolStatus
from backend.app.config import AppConfig

POLICY_IDS = {
    "POL-CRED": "policies/POL-CRED.md",
    "POL-CREDIT": "policies/POL-CREDIT.md",
    "POL-IDV": "policies/POL-IDV.md",
    "POL-SEC": "policies/POL-SEC.md",
    "POL-SEV1": "policies/POL-SEV1.md",
    "SLA": "sla_policy.md",
}


def get_policy(
    config: AppConfig,
    principal: Principal,
    policy_id: str,
) -> ToolResult:
    if principal.trust is not PrincipalTrust.AUTHENTICATED:
        return ToolResult(
            tool_name="get_policy",
            status=ToolStatus.FORBIDDEN,
            error="authenticated principal required",
        )
    path = POLICY_IDS.get(policy_id)
    if path is None:
        return ToolResult(
            tool_name="get_policy",
            status=ToolStatus.INVALID_INPUT,
            error=f"unknown policy id: {policy_id}",
        )
    source_path = Path(config.support_data.root) / path
    text = source_path.read_text(encoding="utf-8")
    return ToolResult(
        tool_name="get_policy",
        status=ToolStatus.OK,
        evidence_id=hashlib.sha256(
            f"{policy_id}:{text}".encode("utf-8")
        ).hexdigest()[:24],
        source_ref=source_path.as_posix(),
        data={"policy_id": policy_id, "text": text},
    )

