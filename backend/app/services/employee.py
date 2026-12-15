from collections.abc import Sequence

from sqlalchemy.orm import Session

from app.models.employee import Employee, EmployeeStatus
from app.repositories.employee import EmployeeRepository
from app.schemas.employee import EmployeeCreate, EmployeeUpdate


class EmployeeNotFoundError(Exception):
    """Raised when an employee does not exist."""


class EmployeeConflictError(Exception):
    """Raised when an employee uniqueness rule is violated."""


class EmployeeService:
    """Business rules for employee CRUD operations."""

    def __init__(self, db: Session) -> None:
        self.repository = EmployeeRepository(db)

    def create(self, request: EmployeeCreate) -> Employee:
        if self.repository.get_by_employee_id(request.employee_id):
            raise EmployeeConflictError("Employee ID already exists")

        if self.repository.get_by_email(request.email):
            raise EmployeeConflictError("Employee email already exists")

        if request.user_id is not None and self.repository.get_by_user_id(
            request.user_id,
        ):
            raise EmployeeConflictError("User account is already linked")

        employee = Employee(**request.model_dump())
        return self.repository.create(employee)

    def get(self, employee_id: int) -> Employee:
        employee = self.repository.get_by_id(employee_id)
        if employee is None:
            raise EmployeeNotFoundError("Employee not found")

        return employee

    def get_by_user_id(self, user_id: int) -> Employee:
        employee = self.repository.get_by_user_id(user_id)
        if employee is None:
            raise EmployeeNotFoundError("Employee profile not found")

        return employee

    def update(
        self,
        employee_id: int,
        request: EmployeeUpdate,
    ) -> Employee:
        employee = self.get(employee_id)
        updates = request.model_dump(exclude_unset=True)

        if "email" in updates:
            existing = self.repository.get_by_email(updates["email"])
            if existing is not None and existing.id != employee.id:
                raise EmployeeConflictError("Employee email already exists")

        for field, value in updates.items():
            setattr(employee, field, value)

        return self.repository.update(employee)

    def update_profile(
        self,
        user_id: int,
        request,
    ) -> Employee:
        employee = self.get_by_user_id(user_id)
        updates = request.model_dump(exclude_unset=True)

        for field, value in updates.items():
            setattr(employee, field, value)

        return self.repository.update(employee)

    def delete(self, employee_id: int) -> None:
        employee = self.get(employee_id)
        self.repository.delete(employee)

    def list(
        self,
        *,
        search: str | None = None,
        department_id: int | None = None,
        status: EmployeeStatus | None = None,
        sort_by: str = "employee_id",
        sort_direction: str = "asc",
        page: int = 1,
        page_size: int = 10,
    ) -> tuple[Sequence[Employee], int]:
        return self.repository.list(
            search=search,
            department_id=department_id,
            status=status,
            sort_by=sort_by,
            sort_direction=sort_direction,
            page=page,
            page_size=page_size,
        )
