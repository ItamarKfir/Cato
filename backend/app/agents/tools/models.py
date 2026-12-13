from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class ToolStatus(str, Enum):
    OK = "ok"
    NOT_FOUND = "not_found"
    FORBIDDEN = "forbidden"
    INVALID_INPUT = "invalid_input"
    UNAVAILABLE = "unavailable"


class ToolResult(BaseModel):
    tool_name: str
    status: ToolStatus
    evidence_id: str | None = None
    source_ref: str | None = None
    data: Any = None
    error: str | None = None


class AccountProjection(BaseModel):
    customer_id: str
    company: str
    tier: str
    requester_email: str
    requester_is_registered_admin: bool
    verification_status: str


class SeedCounts(BaseModel):
    accounts: int = Field(ge=0)
    tickets: int = Field(ge=0)

