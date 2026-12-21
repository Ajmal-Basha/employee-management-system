from sqlalchemy.orm import Session

from app.models.employee import Employee
from app.models.leave import LeaveRequest, LeaveStatus
from app.repositories.leave import LeaveRepository
from app.schemas.leave import LeaveRequestCreate


class LeaveNotFoundError(Exception):
    pass


class LeaveValidationError(Exception):
    pass


class LeaveConflictError(Exception):
    pass


class LeaveService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = LeaveRepository(db)

    def get_employee_by_user(self, user_id: int) -> Employee:
        employee = self.db.query(Employee).filter(Employee.user_id == user_id).first()
        if employee is None:
            raise LeaveNotFoundError("Linked employee profile not found")
        return employee

    def create(self, employee: Employee, request: LeaveRequestCreate) -> LeaveRequest:
        if request.end_date < request.start_date:
            raise LeaveValidationError("End date cannot be before start date")
        if self.repository.has_conflict(employee.id, request.start_date, request.end_date):
            raise LeaveConflictError("An overlapping pending or approved leave request exists")
        total_days = (request.end_date - request.start_date).days + 1
        leave = LeaveRequest(
            employee_id=employee.id,
            leave_type=request.leave_type,
            start_date=request.start_date,
            end_date=request.end_date,
            reason=request.reason.strip(),
            total_days=total_days,
            status=LeaveStatus.pending,
        )
        return self.repository.create(leave)

    def list(self, **filters):
        return self.repository.list(**filters)

    def review(self, leave_id: int, reviewer_id: int, status: LeaveStatus, notes: str | None) -> LeaveRequest:
        leave = self.repository.get_by_id(leave_id)
        if leave is None:
            raise LeaveNotFoundError("Leave request not found")
        if leave.status != LeaveStatus.pending:
            raise LeaveValidationError("Only pending leave requests can be reviewed")
        leave.status = status
        leave.reviewed_by = reviewer_id
        leave.review_notes = notes
        return self.repository.update(leave)

    def cancel(self, leave_id: int, employee: Employee) -> LeaveRequest:
        leave = self.repository.get_by_id(leave_id)
        if leave is None:
            raise LeaveNotFoundError("Leave request not found")
        if leave.employee_id != employee.id:
            raise LeaveValidationError("You can only cancel your own leave requests")
        if leave.status != LeaveStatus.pending:
            raise LeaveValidationError("Only pending leave requests can be cancelled")
        leave.status = LeaveStatus.cancelled
        return self.repository.update(leave)
