from collections.abc import Sequence

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.employee import Employee, EmployeeStatus


class EmployeeRepository:
    """Database operations for employee records."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, employee_id: int) -> Employee | None:
        return self.db.get(Employee, employee_id)

    def get_by_employee_id(self, employee_id: str) -> Employee | None:
        return self.db.scalar(
            select(Employee).where(Employee.employee_id == employee_id),
        )

    def get_by_email(self, email: str) -> Employee | None:
        return self.db.scalar(
            select(Employee).where(Employee.email == email),
        )

    def get_by_user_id(self, user_id: int) -> Employee | None:
        return self.db.scalar(
            select(Employee).where(Employee.user_id == user_id),
        )

    def create(self, employee: Employee) -> Employee:
        self.db.add(employee)
        self.db.commit()
        self.db.refresh(employee)
        return employee

    def update(self, employee: Employee) -> Employee:
        self.db.commit()
        self.db.refresh(employee)
        return employee

    def delete(self, employee: Employee) -> None:
        self.db.delete(employee)
        self.db.commit()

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
        query = select(Employee)

        if search:
            pattern = f"%{search.strip()}%"
            query = query.where(
                Employee.employee_id.ilike(pattern)
                | Employee.first_name.ilike(pattern)
                | Employee.last_name.ilike(pattern)
                | Employee.email.ilike(pattern)
            )

        if department_id is not None:
            query = query.where(Employee.department_id == department_id)

        if status is not None:
            query = query.where(Employee.status == status)

        count_query = self._count_query(query)
        total = self.db.scalar(count_query) or 0

        sort_columns = {
            "employee_id": Employee.employee_id,
            "first_name": Employee.first_name,
            "last_name": Employee.last_name,
            "email": Employee.email,
            "department_id": Employee.department_id,
            "joining_date": Employee.joining_date,
            "salary": Employee.salary,
            "status": Employee.status,
        }
        sort_column = sort_columns.get(sort_by, Employee.employee_id)
        query = query.order_by(
            sort_column.desc()
            if sort_direction.lower() == "desc"
            else sort_column.asc()
        )
        offset = (page - 1) * page_size

        employees = self.db.scalars(
            query.offset(offset).limit(page_size),
        ).all()

        return employees, total

    def _count_query(self, query: Select[tuple[Employee]]) -> Select[tuple[int]]:
        return select(func.count()).select_from(query.subquery())
