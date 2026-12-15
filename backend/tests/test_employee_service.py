from datetime import date

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import pytest

from app.database.base import Base
from app.models.department import Department
from app.schemas.employee import EmployeeCreate, EmployeeUpdate
from app.services.employee import (
    EmployeeConflictError,
    EmployeeNotFoundError,
    EmployeeService,
)


engine = create_engine(
    "sqlite+pysqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine)


def valid_employee_data(employee_id: str = "EMP-001") -> dict:
    return {
        "employee_id": employee_id,
        "first_name": "Amina",
        "last_name": "Khan",
        "email": f"{employee_id.lower()}@example.com",
        "phone_number": "9876543210",
        "gender": "female",
        "department_id": 1,
        "designation": "Software Engineer",
        "joining_date": date(2026, 1, 15),
        "employment_type": "full_time",
        "salary": "50000.00",
        "status": "active",
    }


def setup_function() -> None:
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    with TestingSessionLocal() as db:
        db.add(Department(id=1, name="Engineering"))
        db.commit()


def test_employee_service_create_and_get() -> None:
    with TestingSessionLocal() as db:
        service = EmployeeService(db)
        employee = service.create(EmployeeCreate(**valid_employee_data()))

        assert employee.id is not None
        assert service.get(employee.id).email == "emp-001@example.com"


def test_employee_service_rejects_duplicate_employee_id() -> None:
    with TestingSessionLocal() as db:
        service = EmployeeService(db)
        service.create(EmployeeCreate(**valid_employee_data()))

        with pytest.raises(EmployeeConflictError):
            service.create(EmployeeCreate(**valid_employee_data()))


def test_employee_service_update_and_delete() -> None:
    with TestingSessionLocal() as db:
        service = EmployeeService(db)
        employee = service.create(EmployeeCreate(**valid_employee_data()))

        updated = service.update(
            employee.id,
            EmployeeUpdate(designation="Senior Engineer"),
        )
        assert updated.designation == "Senior Engineer"

        service.delete(employee.id)
        with pytest.raises(EmployeeNotFoundError):
            service.get(employee.id)


def test_employee_service_lists_and_counts_records() -> None:
    with TestingSessionLocal() as db:
        service = EmployeeService(db)
        service.create(EmployeeCreate(**valid_employee_data("EMP-001")))
        service.create(EmployeeCreate(**valid_employee_data("EMP-002")))

        employees, total = service.list(
            search="EMP",
            page=1,
            page_size=1,
        )

        assert total == 2
        assert len(employees) == 1
