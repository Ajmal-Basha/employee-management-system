from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.dependencies import get_current_user
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.user import User, UserRole


client = TestClient(app)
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


def setup_function() -> None:
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


def test_dashboard_summary_requires_an_authorized_role() -> None:
    app.dependency_overrides[get_current_user] = lambda: User(
        email="employee@example.com",
        password_hash="hashed-password",
        full_name="Employee User",
        role=UserRole.employee,
        is_active=True,
    )

    response = client.get("/api/dashboard/summary")

    assert response.status_code == 403


def test_dashboard_summary_returns_zero_counts_for_management_role() -> None:
    app.dependency_overrides[get_current_user] = lambda: User(
        email="admin@example.com",
        password_hash="hashed-password",
        full_name="Admin User",
        role=UserRole.admin,
        is_active=True,
    )

    response = client.get("/api/dashboard/summary")

    assert response.status_code == 200
    assert response.json() == {
        "total_employees": 0,
        "active_employees": 0,
        "inactive_employees": 0,
        "total_departments": 0,
        "present_today": 0,
        "absent_today": 0,
        "pending_leave_requests": 0,
    }


def test_dashboard_attendance_returns_seven_day_statistics() -> None:
    app.dependency_overrides[get_current_user] = lambda: User(
        email="hr@example.com",
        password_hash="hashed-password",
        full_name="HR User",
        role=UserRole.hr,
        is_active=True,
    )

    response = client.get("/api/dashboard/attendance")

    assert response.status_code == 200
    assert len(response.json()) == 7


def test_department_statistics_returns_an_empty_list() -> None:
    app.dependency_overrides[get_current_user] = lambda: User(
        email="admin@example.com",
        password_hash="hashed-password",
        full_name="Admin User",
        role=UserRole.admin,
        is_active=True,
    )

    response = client.get("/api/dashboard/department-statistics")

    assert response.status_code == 200
    assert response.json() == []


def teardown_function() -> None:
    app.dependency_overrides.pop(get_current_user, None)
    app.dependency_overrides.pop(get_db, None)
