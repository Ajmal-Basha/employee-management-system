from pydantic import BaseModel


class DashboardSummary(BaseModel):
    """Aggregate counts displayed by the dashboard."""

    total_employees: int = 0
    active_employees: int = 0
    inactive_employees: int = 0
    total_departments: int = 0
    present_today: int = 0
    absent_today: int = 0
    pending_leave_requests: int = 0
