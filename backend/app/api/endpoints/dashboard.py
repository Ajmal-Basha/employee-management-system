from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.authorization import require_roles
from app.models.user import User, UserRole
from app.schemas.dashboard import (
    AttendanceStatistic,
    DashboardSummary,
    DepartmentStatistic,
)
from app.database.session import get_db
from app.models.attendance import Attendance
from app.models.department import Department
from app.models.employee import Employee, EmployeeStatus
from app.models.leave import LeaveRequest, LeaveStatus


router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    current_user: User = Depends(
        require_roles(UserRole.admin, UserRole.hr),
    ),
    db: Session = Depends(get_db),
) -> DashboardSummary:
    today = date.today()
    total_employees = db.scalar(select(func.count()).select_from(Employee)) or 0
    active_employees = db.scalar(select(func.count()).select_from(Employee).where(Employee.status == EmployeeStatus.active)) or 0
    inactive_employees = db.scalar(select(func.count()).select_from(Employee).where(Employee.status == EmployeeStatus.inactive)) or 0
    total_departments = db.scalar(select(func.count()).select_from(Department)) or 0
    present_today = db.scalar(select(func.count()).select_from(Attendance).where(Attendance.attendance_date == today)) or 0
    pending_leaves = db.scalar(select(func.count()).select_from(LeaveRequest).where(LeaveRequest.status == LeaveStatus.pending)) or 0
    return DashboardSummary(
        total_employees=total_employees,
        active_employees=active_employees,
        inactive_employees=inactive_employees,
        total_departments=total_departments,
        present_today=present_today,
        absent_today=max(0, active_employees - present_today),
        pending_leave_requests=pending_leaves,
    )


@router.get("/attendance", response_model=list[AttendanceStatistic])
def get_dashboard_attendance(
    current_user: User = Depends(
        require_roles(UserRole.admin, UserRole.hr),
    ),
    db: Session = Depends(get_db),
) -> list[AttendanceStatistic]:
    today = date.today()
    result: list[AttendanceStatistic] = []
    for offset in range(6, -1, -1):
        chart_date = today - timedelta(days=offset)
        present = db.scalar(
            select(func.count()).select_from(Attendance).where(
                Attendance.attendance_date == chart_date,
                Attendance.status.in_(["present", "late", "half_day"]),
            )
        ) or 0
        absent = db.scalar(
            select(func.count()).select_from(Attendance).where(
                Attendance.attendance_date == chart_date,
                Attendance.status == "absent",
            )
        ) or 0
        on_leave = db.scalar(
            select(func.count()).select_from(LeaveRequest).where(
                LeaveRequest.status == LeaveStatus.approved,
                LeaveRequest.start_date <= chart_date,
                LeaveRequest.end_date >= chart_date,
            )
        ) or 0
        result.append(AttendanceStatistic(date=chart_date, present=present, absent=absent, on_leave=on_leave))
    return result


@router.get(
    "/department-statistics",
    response_model=list[DepartmentStatistic],
)
def get_department_statistics(
    current_user: User = Depends(
        require_roles(UserRole.admin, UserRole.hr),
    ),
    db: Session = Depends(get_db),
) -> list[DepartmentStatistic]:
    rows = db.execute(
        select(Department.name, func.count(Employee.id))
        .join(Employee, Employee.department_id == Department.id, isouter=True)
        .group_by(Department.id, Department.name)
        .order_by(Department.name)
    ).all()
    return [
        DepartmentStatistic(department=name, employee_count=count)
        for name, count in rows
    ]
