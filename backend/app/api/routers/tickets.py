from fastapi import APIRouter, Depends

from backend.app.agents.models import ReviewerPrincipal
from backend.app.agents.tools.tickets import (
    list_support_handoffs,
    search_support_tickets,
)
from backend.app.api.dependencies import reviewer_principal
from backend.app.api.schemas import SupportTicket

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.get("/handoffs", response_model=list[SupportTicket])
def list_handoffs(reviewer: ReviewerPrincipal = Depends(reviewer_principal)):
    return list_support_handoffs(reviewer)


@router.get("/search", response_model=list[SupportTicket])
def search_tickets(
    q: str,
    reviewer: ReviewerPrincipal = Depends(reviewer_principal),
):
    return search_support_tickets(reviewer, q)
