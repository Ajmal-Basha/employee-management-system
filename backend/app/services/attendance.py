from datetime import date, datetime, time

from sqlalchemy.orm import Session

from app.models.attendance import Attendance, AttendanceStatus
from app.models.employee import Employee
from app.repositories.attendance import AttendanceRepository
from app.schemas.attendance import AttendanceCreate, AttendanceUpdate


class AttendanceNotFoundError(Exception):
    pass


class AttendanceConflictError(Exception):
    pass


class AttendanceService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = AttendanceRepository(db)

    def get_employee_by_user(self, user_id: int) -> Employee:
        employee = self.db.query(Employee).filter(Employee.user_id == user_id).first()
        if employee is None:
            raise AttendanceNotFoundError("Linked employee profile not found")
        return employee

    @staticmethod
    def _minutes(check_in: time | None, check_out: time | None) -> int:
        if check_in is None or check_out is None:
            return 0
        return max(
            0,
            (check_out.hour * 60 + check_out.minute)
            - (check_in.hour * 60 + check_in.minute),
        )

    def check_in(self, employee: Employee) -> Attendance:
        today = date.today()
        record = self.repository.get_by_employee_and_date(employee.id, today)
        if record is not None:
            raise AttendanceConflictError("Attendance already checked in for today")
        now = datetime.now().time().replace(microsecond=0)
        record = Attendance(
            employee_id=employee.id,
            attendance_date=today,
            check_in=now,
            status=AttendanceStatus.late if now.hour > 9 or (now.hour == 9 and now.minute > 15) else AttendanceStatus.present,
        )
        return self.repository.create(record)

    def check_out(self, employee: Employee) -> Attendance:
        today = date.today()
        record = self.repository.get_by_employee_and_date(employee.id, today)
        if record is None:
            raise AttendanceNotFoundError("Check-in record not found for today")
        if record.check_out is not None:
            raise AttendanceConflictError("Attendance already checked out for today")
        check_out = datetime.now().time().replace(microsecond=0)
        record.check_out = check_out
        record.total_minutes = self._minutes(
            record.check_in,
            check_out,
        )
        if record.total_minutes < 240:
            record.status = AttendanceStatus.half_day
        return self.repository.update(record)

    def get_today(self, employee: Employee) -> Attendance | None:
        return self.repository.get_by_employee_and_date(employee.id, date.today())

    def list(
        self,
        *,
        attendance_date: date | None = None,
        employee_id: int | None = None,
        status: AttendanceStatus | None = None,
        page: int = 1,
        page_size: int = 10,
    ):
        return self.repository.list(
            attendance_date=attendance_date,
            employee_id=employee_id,
            status=status,
            page=page,
            page_size=page_size,
        )

    def create(self, request: AttendanceCreate) -> Attendance:
        if self.repository.get_by_employee_and_date(request.employee_id, request.attendance_date):
            raise AttendanceConflictError("Attendance already exists for this employee and date")
        employee = self.db.get(Employee, request.employee_id)
        if employee is None:
            raise AttendanceNotFoundError("Employee not found")
        values = request.model_dump(exclude={"employee_id"})
        record = Attendance(
            employee_id=request.employee_id,
            **values,
        )
        record.check_in = request.check_in
        record.check_out = request.check_out
        record.total_minutes = self._minutes(request.check_in, request.check_out)
        return self.repository.create(record)

    def update(self, attendance_id: int, request: AttendanceUpdate) -> Attendance:
        record = self.repository.get_by_id(attendance_id)
        if record is None:
            raise AttendanceNotFoundError("Attendance record not found")
        for field, value in request.model_dump(exclude_unset=True).items():
            setattr(record, field, value)
        record.total_minutes = self._minutes(
            record.check_in,
            record.check_out,
        )
        return self.repository.update(record)
