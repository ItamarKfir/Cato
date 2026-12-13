from fastapi import APIRouter, Depends

from backend.app.agents.models import ReviewerPrincipal
from backend.app.agents.trace import TraceRecorder
from backend.app.api.dependencies import reviewer_principal

router = APIRouter(prefix="/traces", tags=["traces"])


@router.get("/{conversation_id}/{turn_id}")
def replay_trace(
    conversation_id: str,
    turn_id: str,
    _reviewer: ReviewerPrincipal = Depends(reviewer_principal),
):
    return TraceRecorder().replay(conversation_id, turn_id)
