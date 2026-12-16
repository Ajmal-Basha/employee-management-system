from datetime import date, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.models.attendance import AttendanceStatus


class AttendanceUpdate(BaseModel):
    attendance_date: date | None = None
    check_in: time | None = None
    check_out: time | None = None
    status: AttendanceStatus | None = None
    notes: str | None = Field(default=None, max_length=500)


class AttendanceCreate(BaseModel):
    employee_id: int = Field(gt=0)
    attendance_date: date
    check_in: time | None = None
    check_out: time | None = None
    status: AttendanceStatus = AttendanceStatus.present
    notes: str | None = Field(default=None, max_length=500)


class AttendanceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_id: int
    employee_name: str
    employee_code: str
    attendance_date: date
    check_in: time | None
    check_out: time | None
    status: AttendanceStatus
    total_minutes: int
    notes: str | None


class AttendanceListResponse(BaseModel):
    items: list[AttendanceResponse]
    total: int
    page: int
    page_size: int
