from collections.abc import Sequence

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.department import Department, DepartmentStatus
from app.models.employee import Employee


class DepartmentRepository:
    """Database operations for department records."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, department_id: int) -> Department | None:
        return self.db.get(Department, department_id)

    def get_by_name(self, name: str) -> Department | None:
        return self.db.scalar(
            select(Department).where(Department.name == name),
        )

    def employee_exists(self, employee_id: int) -> bool:
        return self.db.get(Employee, employee_id) is not None

    def assigned_employee_count(self, department_id: int) -> int:
        return self.db.scalar(
            select(func.count())
            .select_from(Employee)
            .where(Employee.department_id == department_id),
        ) or 0

    def list_employees(self, department_id: int) -> Sequence[Employee]:
        return self.db.scalars(
            select(Employee)
            .where(Employee.department_id == department_id)
            .order_by(Employee.employee_id.asc()),
        ).all()

    def create(self, department: Department) -> Department:
        self.db.add(department)
        self.db.commit()
        self.db.refresh(department)
        return department

    def update(self, department: Department) -> Department:
        self.db.commit()
        self.db.refresh(department)
        return department

    def delete(self, department: Department) -> None:
        self.db.delete(department)
        self.db.commit()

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
        query = select(Department)

        if search:
            pattern = f"%{search.strip()}%"
            query = query.where(
                Department.name.ilike(pattern)
                | Department.description.ilike(pattern)
            )

        if status is not None:
            query = query.where(Department.status == status)

        total = self.db.scalar(
            self._count_query(query),
        ) or 0

        sort_columns = {
            "name": Department.name,
            "status": Department.status,
            "created_at": Department.created_at,
        }
        sort_column = sort_columns.get(sort_by, Department.name)
        query = query.order_by(
            sort_column.desc()
            if sort_direction.lower() == "desc"
            else sort_column.asc()
        )

        departments = self.db.scalars(
            query.offset((page - 1) * page_size).limit(page_size),
        ).all()

        return departments, total

    def _count_query(
        self,
        query: Select[tuple[Department]],
    ) -> Select[tuple[int]]:
        return select(func.count()).select_from(query.subquery())
