from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from backend.app.agents.models import ApprovalActionType


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)


class ChatResponse(BaseModel):
    conversation_id: str
    turn_id: str
    response: str
    action: str | None = None
    approval_id: str | None = None
    approval_status: str | None = None
    action_result: dict[str, Any] | None = None
    citations: list[dict[str, Any]] = Field(default_factory=list)
    evidence_refs: list[dict[str, Any]] = Field(default_factory=list)
    model_invocations: list[dict[str, Any]] = Field(default_factory=list)


class ApprovalDecisionRequest(BaseModel):
    expected_revision: int = Field(ge=1)
    reason: str = Field(min_length=1)
    edited_payload: dict[str, Any] | None = None


class ApprovalEditRequest(BaseModel):
    expected_revision: int = Field(ge=1)
    patch: dict[str, Any]
    comment: str = Field(min_length=1)


class ApprovalSummary(BaseModel):
    approval_id: str
    conversation_id: str
    account_id: str
    action_type: ApprovalActionType
    status: str
    execution_status: str
    required_role: str
    revision: int
    updated_at: str


class SupportTicket(BaseModel):
    ticket_id: str
    created_at: datetime
    account_id: str
    requester_email: str
    company: str
    site_id: str | None
    product_area: str
    priority: str
    subject: str
    status: str
    body: str | None = None
    channel: str | None = None
    request: str | None = None
    customer_goal: str | None = None
    reason: str | None = None
    conversation_id: str | None = None
    turn_id: str | None = None


class ChatTurn(BaseModel):
    event_id: str
    turn_id: str
    role: str
    event_type: str
    payload: dict[str, Any]
    created_at: str
