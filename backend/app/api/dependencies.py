from __future__ import annotations

import os

from fastapi import Header, HTTPException, status

from backend.app.agents.models import (
    Principal,
    PrincipalTrust,
    ReviewerPrincipal,
)

DEMO_CUSTOMER_TOKENS = {
    "demo-meridian": {
        "requester_email": "nina.haddad@meridian-air.com",
        "account_id": "ACC-1011",
        "site_ids": (),
    },
    "demo-atlas": {
        "requester_email": "sam.dubois@atlas-eng.com",
        "account_id": "ACC-1007",
        "site_ids": ("S-1007-01", "S-1007-02"),
    },
    "demo-bluebird": {
        "requester_email": "priya.patel@bluebirdretail.com",
        "account_id": "ACC-1002",
        "site_ids": ("S-1002-01", "S-1002-02", "S-1002-03"),
    },
    "demo-solstice": {
        "requester_email": "grace.novak@solsticemedia.com",
        "account_id": "ACC-1008",
        "site_ids": ("S-1008-01", "S-1008-02", "S-1008-03"),
    },
    "demo-ironclad": {
        "requester_email": "ravi.tanaka@ironclad-mfg.com",
        "account_id": "ACC-1004",
        "site_ids": ("S-1004-01", "S-1004-02"),
    },
    "demo-verdant": {
        "requester_email": "hana.iyer@verdantfoods.com",
        "account_id": "ACC-1006",
        "site_ids": ("S-1006-01", "S-1006-02"),
    },
    "demo-pinnacle": {
        "requester_email": "daniel.kim@pinnaclehealth.org",
        "account_id": "ACC-1009",
        "site_ids": ("S-1009-01", "S-1009-02", "S-1009-03"),
    },
    "demo-cobalt": {
        "requester_email": "erik.larsen@cobaltmining.co",
        "account_id": "ACC-1010",
        "site_ids": ("S-1010-01", "S-1010-02"),
    },
}

DEMO_REVIEWER_TOKENS = {
    "demo-billing": ("billing",),
    "demo-identity": ("identity",),
    "demo-security": ("security",),
    "demo-incident": ("incident",),
    "demo-support": ("support",),
}


def customer_principal(
    x_customer_token: str | None = Header(default=None),
) -> Principal:
    token = x_customer_token or os.getenv("DEFAULT_DEMO_CUSTOMER_TOKEN")
    identity = DEMO_CUSTOMER_TOKENS.get(token or "")
    if identity is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid customer session",
        )
    return Principal(
        requester_email=identity["requester_email"],
        account_id=identity["account_id"],
        identity_source="demo_session",
        trust=PrincipalTrust.AUTHENTICATED,
        authorized_site_ids=identity["site_ids"],
    )


def reviewer_principal(
    x_reviewer_token: str | None = Header(default=None),
) -> ReviewerPrincipal:
    token = x_reviewer_token or os.getenv("DEFAULT_DEMO_REVIEWER_TOKEN")
    roles = DEMO_REVIEWER_TOKENS.get(token or "")
    if roles is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid reviewer session",
        )
    return ReviewerPrincipal(
        reviewer_id=f"demo:{token}",
        roles=roles,
    )
