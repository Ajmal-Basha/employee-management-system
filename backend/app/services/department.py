from collections.abc import Sequence

from sqlalchemy.orm import Session

from app.models.department import Department, DepartmentStatus
from app.models.employee import Employee
from app.repositories.department import DepartmentRepository
from app.schemas.department import DepartmentCreate, DepartmentUpdate


class DepartmentNotFoundError(Exception):
    """Raised when a department does not exist."""


class DepartmentConflictError(Exception):
    """Raised when a department uniqueness rule is violated."""


class DepartmentInUseError(Exception):
    """Raised when a department is assigned to employees."""


class DepartmentHeadNotFoundError(Exception):
    """Raised when a department head employee does not exist."""


class DepartmentService:
    """Business rules for department CRUD operations."""

    def __init__(self, db: Session) -> None:
        self.repository = DepartmentRepository(db)

    def create(self, request: DepartmentCreate) -> Department:
        if self.repository.get_by_name(request.name):
            raise DepartmentConflictError("Department name already exists")

        self._validate_head_employee(request.head_employee_id)

        department = Department(**request.model_dump())
        return self.repository.create(department)

    def get(self, department_id: int) -> Department:
        department = self.repository.get_by_id(department_id)
        if department is None:
            raise DepartmentNotFoundError("Department not found")

        return department

    def get_employee_count(self, department_id: int) -> int:
        self.get(department_id)
        return self.repository.assigned_employee_count(department_id)

    def list_employees(self, department_id: int) -> Sequence[Employee]:
        self.get(department_id)
        return self.repository.list_employees(department_id)

    def update(
        self,
        department_id: int,
        request: DepartmentUpdate,
    ) -> Department:
        department = self.get(department_id)
        updates = request.model_dump(exclude_unset=True)

        if "name" in updates:
            existing = self.repository.get_by_name(updates["name"])
            if existing is not None and existing.id != department.id:
                raise DepartmentConflictError("Department name already exists")

        if "head_employee_id" in updates:
            self._validate_head_employee(updates["head_employee_id"])

        for field, value in updates.items():
            setattr(department, field, value)

        return self.repository.update(department)

    def delete(self, department_id: int) -> None:
        department = self.get(department_id)

        if self.repository.assigned_employee_count(department_id) > 0:
            raise DepartmentInUseError(
                "Department has assigned employees and cannot be deleted",
            )

        self.repository.delete(department)

    def list(
        self,
        *,
        search: str | None = None,
        status: DepartmentStatus | None = None,
        sort_by: str = "name",
        sort_direction: str = "asc",
        page: int = 1,
        page_size: int = 10,
    ) -> tuple[Sequence[Department], int]:
        return self.repository.list(
            search=search,
            status=status,
            sort_by=sort_by,
            sort_direction=sort_direction,
            page=page,
            page_size=page_size,
        )

    def _validate_head_employee(self, employee_id: int | None) -> None:
        if (
            employee_id is not None
            and not self.repository.employee_exists(employee_id)
        ):
            raise DepartmentHeadNotFoundError(
                "Department head employee not found",
            )
