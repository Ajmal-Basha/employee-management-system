from datetime import date

from sqlalchemy import inspect

from app.database.base import Base
from app.models.department import Department, DepartmentStatus
from app.models.employee import (
    Employee,
    EmployeeStatus,
    EmploymentType,
    Gender,
)


def test_department_model_metadata() -> None:
    table = Department.__table__

    assert table.name == "departments"
    assert table.c.name.unique is True
    assert table.c.name.nullable is False
    assert table.c.status.nullable is False
    assert table.c.head_employee_id.nullable is True


def test_employee_model_metadata() -> None:
    table = Employee.__table__

    assert table.name == "employees"
    assert table.c.employee_id.unique is True
    assert table.c.email.unique is True
    assert table.c.user_id.unique is True
    assert table.c.department_id.nullable is False
    assert table.c.salary.nullable is False
    assert table.c.status.nullable is False


def test_employee_and_department_relationships() -> None:
    employee_mapper = inspect(Employee)
    department_mapper = inspect(Department)

    assert "department" in employee_mapper.relationships
    assert "reporting_manager" in employee_mapper.relationships
    assert "direct_reports" in employee_mapper.relationships
    assert "employees" in department_mapper.relationships
    assert "head_employee" in department_mapper.relationships


def test_employee_model_values() -> None:
    employee = Employee(
        employee_id="EMP-001",
        first_name="Amina",
        last_name="Khan",
        email="amina@example.com",
        phone_number="9876543210",
        gender=Gender.female,
        department_id=1,
        designation="Software Engineer",
        joining_date=date(2026, 1, 15),
        employment_type=EmploymentType.full_time,
        salary=50000,
        status=EmployeeStatus.active,
    )

    assert employee.employee_id == "EMP-001"
    assert employee.gender is Gender.female
    assert employee.employment_type is EmploymentType.full_time
    assert employee.status is EmployeeStatus.active
    assert "departments" in Base.metadata.tables
    assert "employees" in Base.metadata.tables
