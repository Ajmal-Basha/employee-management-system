from datetime import date, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.dependencies import get_current_user
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.department import Department
from app.models.employee import Employee, EmployeeStatus, EmploymentType, Gender
from app.models.user import User, UserRole


engine = create_engine(
    "sqlite+pysqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine)
client = TestClient(app)
previous_db_override = None
previous_user_override = None


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def setup_function() -> None:
    global previous_db_override, previous_user_override
    previous_db_override = app.dependency_overrides.get(get_db)
    previous_user_override = app.dependency_overrides.get(get_current_user)
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = lambda: User(
        id=1,
        email="employee@example.com",
        password_hash="hashed",
        full_name="Amina Khan",
        role=UserRole.employee,
        is_active=True,
    )
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestingSessionLocal() as db:
        db.add(Department(id=1, name="Engineering"))
        db.add(
            Employee(
                id=1,
                user_id=1,
                employee_id="EMP-001",
                first_name="Amina",
                last_name="Khan",
                email="amina@example.com",
                phone_number="9876543210",
                gender=Gender.female,
                department_id=1,
                designation="Engineer",
                joining_date=date(2026, 1, 15),
                employment_type=EmploymentType.full_time,
                salary=50000,
                status=EmployeeStatus.active,
            )
        )
        db.commit()


def teardown_function() -> None:
    if previous_db_override is None:
        app.dependency_overrides.pop(get_db, None)
    else:
        app.dependency_overrides[get_db] = previous_db_override
    if previous_user_override is None:
        app.dependency_overrides.pop(get_current_user, None)
    else:
        app.dependency_overrides[get_current_user] = previous_user_override


def test_employee_submit_and_cancel_leave() -> None:
    start = date.today() + timedelta(days=5)
    end = start + timedelta(days=2)
    response = client.post(
        "/api/leaves/me",
        json={
            "leave_type": "casual",
            "start_date": str(start),
            "end_date": str(end),
            "reason": "Family event",
        },
    )
    assert response.status_code == 201
    request = response.json()
    assert request["total_days"] == 3
    assert request["status"] == "pending"

    duplicate = client.post(
        "/api/leaves/me",
        json={
            "leave_type": "sick",
            "start_date": str(start),
            "end_date": str(start),
            "reason": "Medical appointment",
        },
    )
    assert duplicate.status_code == 409

    cancelled = client.post(f"/api/leaves/{request['id']}/cancel")
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"


def test_admin_can_approve_leave() -> None:
    start = date.today() + timedelta(days=10)
    employee_request = client.post(
        "/api/leaves/me",
        json={
            "leave_type": "vacation",
            "start_date": str(start),
            "end_date": str(start),
            "reason": "Personal vacation",
        },
    )
    leave_id = employee_request.json()["id"]

    app.dependency_overrides[get_current_user] = lambda: User(
        id=2,
        email="admin@example.com",
        password_hash="hashed",
        full_name="Admin",
        role=UserRole.admin,
        is_active=True,
    )
    approved = client.post(
        f"/api/leaves/{leave_id}/approve",
        json={"review_notes": "Approved"},
    )
    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"
    assert approved.json()["review_notes"] == "Approved"
