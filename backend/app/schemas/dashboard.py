from datetime import date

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


class AttendanceStatistic(BaseModel):
    """Attendance totals for one date."""

    date: date
    present: int = 0
    absent: int = 0
    on_leave: int = 0


class DepartmentStatistic(BaseModel):
    """Employee count for one department."""

    department: str
    employee_count: int = 0
