from datetime import date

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


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


client = TestClient(app)
previous_get_db_override = None
previous_current_user_override = None


def setup_function() -> None:
    global previous_get_db_override, previous_current_user_override
    previous_get_db_override = app.dependency_overrides.get(get_db)
    previous_current_user_override = app.dependency_overrides.get(get_current_user)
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
    if previous_get_db_override is None:
        app.dependency_overrides.pop(get_db, None)
    else:
        app.dependency_overrides[get_db] = previous_get_db_override
    if previous_current_user_override is None:
        app.dependency_overrides.pop(get_current_user, None)
    else:
        app.dependency_overrides[get_current_user] = previous_current_user_override


def test_check_in_check_out_and_get_today() -> None:
    check_in = client.post("/api/attendance/me/check-in")
    assert check_in.status_code == 200
    assert check_in.json()["employee_code"] == "EMP-001"
    assert check_in.json()["check_in"] is not None

    duplicate = client.post("/api/attendance/me/check-in")
    assert duplicate.status_code == 409

    check_out = client.post("/api/attendance/me/check-out")
    assert check_out.status_code == 200
    assert check_out.json()["check_out"] is not None

    today = client.get("/api/attendance/me/today")
    assert today.status_code == 200
    assert today.json()["employee_id"] == 1


def test_admin_can_create_and_list_attendance() -> None:
    app.dependency_overrides[get_current_user] = lambda: User(
        id=2,
        email="admin@example.com",
        password_hash="hashed",
        full_name="Admin",
        role=UserRole.admin,
        is_active=True,
    )
    response = client.post(
        "/api/attendance",
        json={
            "employee_id": 1,
            "attendance_date": str(date.today()),
            "check_in": "09:00:00",
            "check_out": "17:30:00",
            "status": "present",
        },
    )
    assert response.status_code == 201
    assert response.json()["total_minutes"] == 510

    listed = client.get("/api/attendance")
    assert listed.status_code == 200
    assert listed.json()["total"] == 1
