from __future__ import annotations

from fastapi import APIRouter, Depends

from backend.app.agents.actions import (
    decide_approval,
    edit_approval,
    get_approval,
    list_approvals,
)
from backend.app.agents.models import ReviewerPrincipal
from backend.app.api.dependencies import reviewer_principal
from backend.app.api.schemas import ApprovalDecisionRequest, ApprovalEditRequest

router = APIRouter(prefix="/approvals", tags=["approvals"])


@router.get("")
def list_pending_approvals(
    status: str = "pending",
    reviewer: ReviewerPrincipal = Depends(reviewer_principal),
):
    return [
        record.model_dump(mode="json")
        for record in list_approvals(
            reviewer,
            status=status,
            include_test_records=False,
            include_incomplete=False,
        )
    ]


@router.get("/{approval_id}")
def read_approval(
    approval_id: str,
    reviewer: ReviewerPrincipal = Depends(reviewer_principal),
):
    return get_approval(reviewer, approval_id).model_dump(mode="json")


@router.patch("/{approval_id}")
def edit_pending_approval(
    approval_id: str,
    request: ApprovalEditRequest,
    reviewer: ReviewerPrincipal = Depends(reviewer_principal),
):
    return edit_approval(
        reviewer,
        approval_id,
        expected_revision=request.expected_revision,
        patch=request.patch,
        comment=request.comment,
    ).model_dump(mode="json")


@router.post("/{approval_id}/approve")
def approve_pending(
    approval_id: str,
    request: ApprovalDecisionRequest,
    reviewer: ReviewerPrincipal = Depends(reviewer_principal),
):
    return decide_approval(
        reviewer,
        approval_id,
        decision="approve",
        reason=request.reason,
        expected_revision=request.expected_revision,
        edited_payload=request.edited_payload,
    ).model_dump(mode="json")


@router.post("/{approval_id}/reject")
def reject_pending(
    approval_id: str,
    request: ApprovalDecisionRequest,
    reviewer: ReviewerPrincipal = Depends(reviewer_principal),
):
    return decide_approval(
        reviewer,
        approval_id,
        decision="reject",
        reason=request.reason,
        expected_revision=request.expected_revision,
    ).model_dump(mode="json")
