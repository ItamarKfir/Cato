from datetime import datetime

from fastapi import APIRouter, Depends, Query

from backend.app.agents.models import ReviewerPrincipal
from backend.app.api.dependencies import reviewer_principal
from backend.app.operations import daily_operations_report

router = APIRouter(prefix="/operations", tags=["operations"])


@router.get("/daily")
def get_daily_operations(
    as_of: datetime | None = Query(default=None),
    reviewer: ReviewerPrincipal = Depends(reviewer_principal),
):
    if "support" not in reviewer.roles:
        raise PermissionError("support reviewer role required")
    return daily_operations_report(as_of)
