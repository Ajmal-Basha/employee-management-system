from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.authorization import require_roles
from app.database.session import get_db
from app.models.attendance import Attendance
from app.models.employee import Employee
from app.models.leave import LeaveRequest
from app.models.user import User, UserRole
from app.schemas.report import AttendanceReportRow, EmployeeReportRow, LeaveReportRow


router = APIRouter()
management_roles = require_roles(UserRole.admin, UserRole.hr)


@router.get("/employees", response_model=list[EmployeeReportRow])
def employee_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(management_roles),
) -> list[EmployeeReportRow]:
    employees = db.scalars(select(Employee).order_by(Employee.first_name, Employee.last_name)).all()
    return [
        EmployeeReportRow(
            employee_id=employee.employee_id,
            name=f"{employee.first_name} {employee.last_name}",
            email=employee.email,
            department=employee.department.name,
            designation=employee.designation,
            status=employee.status.value,
        )
        for employee in employees
    ]


@router.get("/attendance", response_model=list[AttendanceReportRow])
def attendance_report(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    employee_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(management_roles),
) -> list[AttendanceReportRow]:
    query = select(Attendance)
    if start_date is not None:
        query = query.where(Attendance.attendance_date >= start_date)
    if end_date is not None:
        query = query.where(Attendance.attendance_date <= end_date)
    if employee_id is not None:
        query = query.where(Attendance.employee_id == employee_id)
    records = db.scalars(query.order_by(Attendance.attendance_date.desc(), Attendance.employee_id)).all()
    return [
        AttendanceReportRow(
            attendance_date=record.attendance_date,
            employee_id=record.employee.employee_id,
            employee_name=f"{record.employee.first_name} {record.employee.last_name}",
            check_in=record.check_in,
            check_out=record.check_out,
            status=record.status.value,
            total_minutes=record.total_minutes,
        )
        for record in records
    ]


@router.get("/leaves", response_model=list[LeaveReportRow])
def leave_report(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(management_roles),
) -> list[LeaveReportRow]:
    query = select(LeaveRequest)
    if start_date is not None:
        query = query.where(LeaveRequest.start_date >= start_date)
    if end_date is not None:
        query = query.where(LeaveRequest.end_date <= end_date)
    records = db.scalars(query.order_by(LeaveRequest.start_date.desc())).all()
    return [
        LeaveReportRow(
            employee_id=record.employee.employee_id,
            employee_name=f"{record.employee.first_name} {record.employee.last_name}",
            leave_type=record.leave_type,
            start_date=record.start_date,
            end_date=record.end_date,
            total_days=record.total_days,
            status=record.status,
        )
        for record in records
    ]
