from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.dependencies import get_current_user
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.user import User, UserRole


engine = create_engine(
    "sqlite+pysqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine)
client = TestClient(app)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def setup_function() -> None:
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = lambda: User(
        id=1,
        email="admin@example.com",
        password_hash="hashed",
        full_name="Admin",
        role=UserRole.admin,
        is_active=True,
    )
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


def teardown_function() -> None:
    app.dependency_overrides.pop(get_db, None)
    app.dependency_overrides.pop(get_current_user, None)


def test_employee_report_returns_empty_list_without_data() -> None:
    response = client.get("/api/reports/employees")
    assert response.status_code == 200
    assert response.json() == []


def test_attendance_report_returns_empty_list_without_data() -> None:
    response = client.get("/api/reports/attendance")
    assert response.status_code == 200
    assert response.json() == []


def test_leave_report_returns_empty_list_without_data() -> None:
    response = client.get("/api/reports/leaves")
    assert response.status_code == 200
    assert response.json() == []
