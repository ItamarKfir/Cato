from __future__ import annotations

import csv
import json
from pathlib import Path
from datetime import datetime

from sqlalchemy.dialects.postgresql import insert

from backend.app.agents.precheck import redact_sensitive_text
from backend.app.agents.tools.models import SeedCounts
from backend.app.config import AppConfig
from backend.app.db import (
    SUPPORT_ACCOUNTS,
    SUPPORT_TICKETS,
    create_agent_schema,
    engine,
)

DEFAULT_DATABASE_URL = "postgresql://cato:cato@localhost:5433/cato_rag"


def initialize_support_schema(database_url: str | None = None) -> None:
    create_agent_schema(database_url)


def seed_support_data(config: AppConfig, database_url: str | None = None) -> SeedCounts:
    initialize_support_schema(database_url)
    db_engine = engine(database_url)
    root = Path(config.support_data.root)
    accounts_path = root / "tickets" / "accounts.csv"
    tickets_path = root / "tickets" / "tickets.jsonl"

    with accounts_path.open("r", encoding="utf-8", newline="") as stream:
        accounts = list(csv.DictReader(stream))
    tickets: list[dict] = []
    with tickets_path.open("r", encoding="utf-8") as stream:
        for line in stream:
            if line.strip():
                tickets.append(json.loads(line))

    with db_engine.begin() as connection:
        for account in accounts:
            statement = insert(SUPPORT_ACCOUNTS).values(**account)
            connection.execute(
                statement.on_conflict_do_update(
                    index_elements=[SUPPORT_ACCOUNTS.c.customer_id],
                    set_={
                        "company": statement.excluded.company,
                        "tier": statement.excluded.tier,
                        "email_domain": statement.excluded.email_domain,
                        "registered_admin_contact": statement.excluded.registered_admin_contact,
                    },
                )
            )
        for ticket in tickets:
            subject, _, _ = redact_sensitive_text(ticket["subject"])
            body, _, _ = redact_sensitive_text(ticket["body"])
            raw = dict(ticket)
            raw["subject"] = subject
            raw["body"] = body
            statement = insert(SUPPORT_TICKETS).values(
                **{
                    **ticket,
                    "created_at": datetime.fromisoformat(
                        ticket["created_at"].replace("Z", "+00:00")
                    ),
                    "subject": subject,
                    "body": body,
                    "raw_json": raw,
                }
            )
            connection.execute(
                statement.on_conflict_do_update(
                    index_elements=[SUPPORT_TICKETS.c.ticket_id],
                    set_={
                        "customer_name": statement.excluded.customer_name,
                        "requester_email": statement.excluded.requester_email,
                        "company": statement.excluded.company,
                        "tier": statement.excluded.tier,
                        "site_id": statement.excluded.site_id,
                        "product_area": statement.excluded.product_area,
                        "priority": statement.excluded.priority,
                        "subject": statement.excluded.subject,
                        "body": statement.excluded.body,
                        "status": statement.excluded.status,
                        "raw_json": statement.excluded.raw_json,
                    },
                )
            )
    return SeedCounts(accounts=len(accounts), tickets=len(tickets))

