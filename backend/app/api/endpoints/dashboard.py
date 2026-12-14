from fastapi import APIRouter, Depends

from app.core.authorization import require_roles
from app.models.user import User, UserRole
from app.schemas.dashboard import (
    AttendanceStatistic,
    DashboardSummary,
    DepartmentStatistic,
)


router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    current_user: User = Depends(
        require_roles(UserRole.admin, UserRole.hr),
    ),
) -> DashboardSummary:
    """Return dashboard counts for authorized management roles."""

    return DashboardSummary()


@router.get("/attendance", response_model=list[AttendanceStatistic])
def get_dashboard_attendance(
    current_user: User = Depends(
        require_roles(UserRole.admin, UserRole.hr),
    ),
) -> list[AttendanceStatistic]:
    """Return attendance statistics for dashboard charts."""

    return []


@router.get(
    "/department-statistics",
    response_model=list[DepartmentStatistic],
)
def get_department_statistics(
    current_user: User = Depends(
        require_roles(UserRole.admin, UserRole.hr),
    ),
) -> list[DepartmentStatistic]:
    """Return department-wise employee counts."""

    return []
