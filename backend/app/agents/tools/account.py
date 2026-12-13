from __future__ import annotations

import hashlib

from sqlalchemy import select

from backend.app.agents.models import Principal, PrincipalTrust
from backend.app.agents.tools.models import (
    AccountProjection,
    ToolResult,
    ToolStatus,
)
from backend.app.db import SUPPORT_ACCOUNTS, engine


def lookup_account(
    principal: Principal,
    *,
    account_id: str | None = None,
    requester_email: str | None = None,
    database_url: str | None = None,
) -> ToolResult:
    if account_id is not None and account_id != principal.account_id:
        return _forbidden("lookup_account")
    if requester_email is not None and requester_email != principal.requester_email:
        return _forbidden("lookup_account")

    with engine(database_url).connect() as connection:
        row = connection.execute(
            select(
                SUPPORT_ACCOUNTS.c.customer_id,
                SUPPORT_ACCOUNTS.c.company,
                SUPPORT_ACCOUNTS.c.tier,
                SUPPORT_ACCOUNTS.c.registered_admin_contact,
            ).where(
                SUPPORT_ACCOUNTS.c.customer_id == principal.account_id
            )
        ).one_or_none()
    if row is None:
        return ToolResult(
            tool_name="lookup_account",
            status=ToolStatus.NOT_FOUND,
            error="account not found",
        )

    customer_id, company, tier, registered_admin_contact = row
    authenticated = principal.trust is PrincipalTrust.AUTHENTICATED
    projection = AccountProjection(
        customer_id=customer_id,
        company=company,
        tier=tier,
        requester_email=principal.requester_email,
        requester_is_registered_admin=(
            principal.requester_email.lower()
            == registered_admin_contact.lower()
        ),
        verification_status=(
            "authenticated"
            if authenticated
            else "restricted_email_comparison"
        ),
    )
    identity = f"{customer_id}:{principal.requester_email}:{authenticated}"
    return ToolResult(
        tool_name="lookup_account",
        status=ToolStatus.OK,
        evidence_id=_evidence_id("lookup_account", identity),
        source_ref="Docs/support_agent_home_task/data/tickets/accounts.csv",
        data=projection.model_dump(),
    )


def _forbidden(tool_name: str) -> ToolResult:
    return ToolResult(
        tool_name=tool_name,
        status=ToolStatus.FORBIDDEN,
        error="requested identity is outside the trusted principal scope",
    )


def _evidence_id(tool: str, value: str) -> str:
    return hashlib.sha256(f"{tool}:{value}".encode("utf-8")).hexdigest()[:24]

