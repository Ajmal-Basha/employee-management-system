from datetime import date, time

from pydantic import BaseModel

from app.models.leave import LeaveStatus, LeaveType


class EmployeeReportRow(BaseModel):
    employee_id: str
    name: str
    email: str
    department: str
    designation: str
    status: str


class AttendanceReportRow(BaseModel):
    attendance_date: date
    employee_id: str
    employee_name: str
    check_in: time | None
    check_out: time | None
    status: str
    total_minutes: int


class LeaveReportRow(BaseModel):
    employee_id: str
    employee_name: str
    leave_type: LeaveType
    start_date: date
    end_date: date
    total_days: int
    status: LeaveStatus
