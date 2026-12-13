from fastapi import APIRouter, Depends

from app.core.authorization import require_roles
from app.models.user import User, UserRole
from app.schemas.dashboard import DashboardSummary


router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    current_user: User = Depends(
        require_roles(UserRole.admin, UserRole.hr),
    ),
) -> DashboardSummary:
    """Return dashboard counts for authorized management roles."""

    return DashboardSummary()
