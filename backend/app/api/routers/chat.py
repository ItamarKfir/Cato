from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from backend.app.agents.models import Principal
from backend.app.agents.cleanup import clear_conversation, clear_customer_demo_data
from backend.app.api.dependencies import customer_principal, reviewer_principal
from backend.app.agents.models import ReviewerPrincipal
from backend.app.agents.cleanup import reset_generated_demo_data
from backend.app.api.schemas import ChatRequest, ChatResponse, ChatTurn
from backend.app.agents.conversation import (
    list_conversation_events,
    list_conversation_sessions,
)

router = APIRouter(prefix="/chat", tags=["chat"])


@router.get("/sessions")
def list_chat_sessions(
    principal: Principal = Depends(customer_principal),
):
    return list_conversation_sessions(principal)


@router.delete("/sessions")
def clear_my_sessions(
    principal: Principal = Depends(customer_principal),
):
    return {
        "cleared": True,
        "deleted": clear_customer_demo_data(principal),
    }


@router.post("/{conversation_id}", response_model=ChatResponse)
def send_message(
    conversation_id: str,
    request: ChatRequest,
    http_request: Request,
    principal: Principal = Depends(customer_principal),
):
    result = http_request.app.state.conversation_service.handle_turn(
        conversation_id,
        request.message,
        principal,
    )
    return ChatResponse(
        conversation_id=conversation_id,
        turn_id=result["turn_id"],
        response=result.get("final_response", ""),
        action=result.get("validated_action"),
        approval_id=result.get("approval_id"),
        approval_status=result.get("approval_status"),
        action_result=result.get("action_result"),
        citations=[
            reference.model_dump(mode="json")
            for reference in result.get("evidence_refs", [])
        ],
        evidence_refs=[
            reference.model_dump(mode="json")
            for reference in result.get("evidence_refs", [])
        ],
        model_invocations=result.get("model_invocations", []),
    )


@router.get("/{conversation_id}", response_model=list[ChatTurn])
def get_chat_history(
    conversation_id: str,
    principal: Principal = Depends(customer_principal),
):
    return [
        ChatTurn(
            event_id=event["event_id"],
            turn_id=event["turn_id"],
            role=event["role"],
            event_type=event["event_type"],
            payload=event["safe_payload"],
            created_at=event["created_at"],
        )
        for event in list_conversation_events(principal, conversation_id)
    ]


@router.delete("/reset-demo")
def reset_demo_data(
    reviewer: ReviewerPrincipal = Depends(reviewer_principal),
):
    if "support" not in reviewer.roles:
        raise HTTPException(
            status_code=403,
            detail="support reviewer role required",
        )
    return {
        "cleared": True,
        "deleted": reset_generated_demo_data(reviewer),
    }


@router.delete("/{conversation_id}")
def clear_chat_history(
    conversation_id: str,
    principal: Principal = Depends(customer_principal),
):
    deleted = clear_conversation(principal, conversation_id)
    return {
        "conversation_id": conversation_id,
        "cleared": True,
        "deleted": deleted,
    }
