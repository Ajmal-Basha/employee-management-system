from datetime import date

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import pytest

from app.database.base import Base
from app.models.department import Department
from app.models.employee import (
    Employee,
    EmployeeStatus,
    EmploymentType,
    Gender,
)
from app.schemas.department import DepartmentCreate, DepartmentUpdate
from app.services.department import (
    DepartmentConflictError,
    DepartmentHeadNotFoundError,
    DepartmentInUseError,
    DepartmentNotFoundError,
    DepartmentService,
)


engine = create_engine(
    "sqlite+pysqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine)


def setup_function() -> None:
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


def create_department(
    db,
    name: str = "Engineering",
) -> Department:
    return DepartmentService(db).create(
        DepartmentCreate(name=name, description="Engineering team"),
    )


def create_employee(db, department_id: int) -> Employee:
    employee = Employee(
        employee_id="EMP-001",
        first_name="Amina",
        last_name="Khan",
        email="amina@example.com",
        phone_number="9876543210",
        gender=Gender.female,
        department_id=department_id,
        designation="Software Engineer",
        joining_date=date(2026, 1, 15),
        employment_type=EmploymentType.full_time,
        salary=50000,
        status=EmployeeStatus.active,
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee


def test_department_service_create_get_and_update() -> None:
    with TestingSessionLocal() as db:
        service = DepartmentService(db)
        department = service.create(
            DepartmentCreate(name="Engineering", description="Engineering team"),
        )

        assert service.get(department.id).name == "Engineering"

        updated = service.update(
            department.id,
            DepartmentUpdate(description="Updated description"),
        )
        assert updated.description == "Updated description"


def test_department_service_rejects_duplicate_name() -> None:
    with TestingSessionLocal() as db:
        service = DepartmentService(db)
        create_department(db)

        with pytest.raises(DepartmentConflictError):
            service.create(DepartmentCreate(name="Engineering"))


def test_department_service_rejects_missing_head_employee() -> None:
    with TestingSessionLocal() as db:
        service = DepartmentService(db)

        with pytest.raises(DepartmentHeadNotFoundError):
            service.create(
                DepartmentCreate(
                    name="Engineering",
                    head_employee_id=999,
                ),
            )


def test_department_service_prevents_delete_with_assigned_employee() -> None:
    with TestingSessionLocal() as db:
        department = create_department(db)
        create_employee(db, department.id)
        service = DepartmentService(db)

        with pytest.raises(DepartmentInUseError):
            service.delete(department.id)


def test_department_service_delete_and_not_found() -> None:
    with TestingSessionLocal() as db:
        department = create_department(db)
        service = DepartmentService(db)

        service.delete(department.id)

        with pytest.raises(DepartmentNotFoundError):
            service.get(department.id)
