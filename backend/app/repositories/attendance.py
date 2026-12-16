from datetime import date
from collections.abc import Sequence

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.attendance import Attendance, AttendanceStatus


class AttendanceRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, attendance_id: int) -> Attendance | None:
        return self.db.get(Attendance, attendance_id)

    def get_by_employee_and_date(
        self,
        employee_id: int,
        attendance_date: date,
    ) -> Attendance | None:
        return self.db.scalar(
            select(Attendance).where(
                Attendance.employee_id == employee_id,
                Attendance.attendance_date == attendance_date,
            )
        )

    def create(self, attendance: Attendance) -> Attendance:
        self.db.add(attendance)
        self.db.commit()
        self.db.refresh(attendance)
        return attendance

    def update(self, attendance: Attendance) -> Attendance:
        self.db.commit()
        self.db.refresh(attendance)
        return attendance

    def delete(self, attendance: Attendance) -> None:
        self.db.delete(attendance)
        self.db.commit()

    def list(
        self,
        *,
        attendance_date: date | None = None,
        employee_id: int | None = None,
        status: AttendanceStatus | None = None,
        page: int = 1,
        page_size: int = 10,
    ) -> tuple[Sequence[Attendance], int]:
        query = select(Attendance)
        if attendance_date is not None:
            query = query.where(Attendance.attendance_date == attendance_date)
        if employee_id is not None:
            query = query.where(Attendance.employee_id == employee_id)
        if status is not None:
            query = query.where(Attendance.status == status)

        total = self.db.scalar(
            select(func.count()).select_from(query.subquery())
        ) or 0
        records = self.db.scalars(
            query.order_by(
                Attendance.attendance_date.desc(),
                Attendance.employee_id.asc(),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()
        return records, total
