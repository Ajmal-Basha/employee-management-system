import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import verify_password
from app.database.base import Base
from app.models import (
    Attendance,
    Department,
    Employee,
    LeaveRequest,
    User,
    UserRole,
)
from app.seed import seed_development_data, seed_initial_admin
import app.seed as seed_module


engine = create_engine(
    "sqlite+pysqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine)
DEV_PASSWORD = "WorkHive-Local-Only-2026!"


def setup_function() -> None:
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


def test_seed_initial_admin_creates_an_admin() -> None:
    with TestingSessionLocal() as db:
        user = seed_initial_admin(
            db=db,
            email="admin@example.com",
            password="StrongPassword123!",
            full_name="System Administrator",
        )

        assert user.id is not None
        assert user.role is UserRole.admin
        assert verify_password("StrongPassword123!", user.password_hash)


def test_seed_initial_admin_is_idempotent() -> None:
    with TestingSessionLocal() as db:
        first = seed_initial_admin(
            db=db,
            email="admin@example.com",
            password="StrongPassword123!",
            full_name="System Administrator",
        )
        second = seed_initial_admin(
            db=db,
            email="admin@example.com",
            password="DifferentPassword123!",
            full_name="Changed Name",
        )

        assert first.id == second.id
        assert db.scalar(select(User).where(User.email == "admin@example.com"))
        assert db.scalar(select(User)).id == first.id


def test_development_seed_is_complete_and_idempotent() -> None:
    with TestingSessionLocal() as db:
        first_counts = seed_development_data(db, DEV_PASSWORD)
        second_counts = seed_development_data(db, DEV_PASSWORD)

        assert first_counts == {
            "admins": 2,
            "hr_users": 4,
            "employee_users": 25,
            "employee_profiles": 25,
            "departments": 6,
            "attendance_records": 500,
            "leave_requests": 50,
        }
        assert second_counts == first_counts
        assert db.scalar(select(func.count()).select_from(User)) == 31
        assert db.scalar(select(func.count()).select_from(Employee)) == 25
        assert db.scalar(select(func.count()).select_from(Department)) == 6
        assert db.scalar(select(func.count()).select_from(Attendance)) == 500
        assert db.scalar(select(func.count()).select_from(LeaveRequest)) == 50
        assert {
            status.value
            for status in db.scalars(select(Attendance.status)).all()
        } == {"present", "late", "absent", "half_day"}

        employees = db.scalars(select(Employee)).all()
        employee_ids = {employee.id for employee in employees}
        assert len({employee.employee_id for employee in employees}) == 25
        assert len({employee.email for employee in employees}) == 25
        assert all(employee.user_id is not None for employee in employees)
        assert all(
            employee.reporting_manager_id in employee_ids
            for employee in employees
            if employee.reporting_manager_id is not None
        )
        employee_by_id = {employee.id: employee for employee in employees}
        assert all(
            employee_by_id[employee.reporting_manager_id].department_id
            == employee.department_id
            for employee in employees
            if employee.reporting_manager_id is not None
        )
        assert all(
            department.head_employee_id in employee_ids
            and employee_by_id[department.head_employee_id].department_id
            == department.id
            for department in db.scalars(select(Department)).all()
        )

        leave_requests = db.scalars(select(LeaveRequest)).all()
        reviewer_ids = {
            request.reviewed_by
            for request in leave_requests
            if request.reviewed_by is not None
        }
        reviewers = db.scalars(
            select(User).where(User.id.in_(reviewer_ids))
        ).all()
        assert all(reviewer.role is UserRole.hr for reviewer in reviewers)
        assert {request.status.value for request in leave_requests} == {
            "pending",
            "approved",
            "rejected",
            "cancelled",
        }

        sample_admin = db.scalar(
            select(User).where(User.email == "admin@workhive.test")
        )
        sample_employee = db.scalar(
            select(User).where(User.email == "employee001@workhive.test")
        )
        assert sample_admin is not None
        assert sample_employee is not None
        assert verify_password(DEV_PASSWORD, sample_admin.password_hash)
        assert verify_password(DEV_PASSWORD, sample_employee.password_hash)


def test_development_seed_rolls_back_on_failure(monkeypatch) -> None:
    original_hash_password = seed_module.hash_password
    hash_calls = 0

    def fail_during_seed(password: str) -> str:
        nonlocal hash_calls
        hash_calls += 1
        if hash_calls == 3:
            raise RuntimeError("Simulated seed failure")
        return original_hash_password(password)

    monkeypatch.setattr(seed_module, "hash_password", fail_during_seed)
    with TestingSessionLocal() as db:
        with pytest.raises(RuntimeError, match="Simulated seed failure"):
            seed_development_data(db, DEV_PASSWORD)

        assert db.scalar(select(func.count()).select_from(User)) == 0
        assert db.scalar(select(func.count()).select_from(Department)) == 0
