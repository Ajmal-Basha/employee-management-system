from datetime import date

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.dependencies import get_current_user
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.employee import (
    Employee,
    EmployeeStatus,
    EmploymentType,
    Gender,
)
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


def override_get_current_user() -> User:
    return User(
        email="admin@example.com",
        password_hash="hashed-password",
        full_name="Admin User",
        role=UserRole.admin,
        is_active=True,
    )


client = TestClient(app)
previous_get_db_override = None
previous_current_user_override = None


def setup_function() -> None:
    global previous_get_db_override
    global previous_current_user_override

    previous_get_db_override = app.dependency_overrides.get(get_db)
    previous_current_user_override = app.dependency_overrides.get(
        get_current_user,
    )
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_get_current_user

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


def teardown_function() -> None:
    if previous_get_db_override is None:
        app.dependency_overrides.pop(get_db, None)
    else:
        app.dependency_overrides[get_db] = previous_get_db_override

    if previous_current_user_override is None:
        app.dependency_overrides.pop(get_current_user, None)
    else:
        app.dependency_overrides[get_current_user] = previous_current_user_override


def create_department(name: str = "Engineering") -> dict:
    response = client.post(
        "/api/departments",
        json={
            "name": name,
            "description": "Engineering team",
            "status": "active",
        },
    )
    assert response.status_code == 201
    return response.json()


def test_create_get_update_and_list_department() -> None:
    department = create_department()

    get_response = client.get(f"/api/departments/{department['id']}")
    assert get_response.status_code == 200
    assert get_response.json()["employee_count"] == 0

    update_response = client.put(
        f"/api/departments/{department['id']}",
        json={"description": "Updated description"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["description"] == "Updated description"

    list_response = client.get("/api/departments", params={"search": "Eng"})
    assert list_response.status_code == 200
    assert list_response.json()["total"] == 1


def test_department_rejects_duplicate_name() -> None:
    create_department()

    response = client.post(
        "/api/departments",
        json={"name": "Engineering"},
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Department name already exists"}


def test_department_delete_is_blocked_when_employees_are_assigned() -> None:
    department = create_department()

    with TestingSessionLocal() as db:
        db.add(
            Employee(
                employee_id="EMP-001",
                first_name="Amina",
                last_name="Khan",
                email="amina@example.com",
                phone_number="9876543210",
                gender=Gender.female,
                department_id=department["id"],
                designation="Software Engineer",
                joining_date=date(2026, 1, 15),
                employment_type=EmploymentType.full_time,
                salary=50000,
                status=EmployeeStatus.active,
            ),
        )
        db.commit()

    response = client.delete(f"/api/departments/{department['id']}")

    assert response.status_code == 409
    assert "assigned employees" in response.json()["detail"]


def test_department_endpoint_rejects_employee_role() -> None:
    app.dependency_overrides[get_current_user] = lambda: User(
        email="employee@example.com",
        password_hash="hashed-password",
        full_name="Employee User",
        role=UserRole.employee,
        is_active=True,
    )

    response = client.get("/api/departments")

    assert response.status_code == 403


def test_department_employees_endpoint_lists_assigned_employees() -> None:
    department = create_department()

    with TestingSessionLocal() as db:
        db.add(
            Employee(
                employee_id="EMP-001",
                first_name="Amina",
                last_name="Khan",
                email="amina@example.com",
                phone_number="9876543210",
                gender=Gender.female,
                department_id=department["id"],
                designation="Software Engineer",
                joining_date=date(2026, 1, 15),
                employment_type=EmploymentType.full_time,
                salary=50000,
                status=EmployeeStatus.active,
            ),
        )
        db.commit()

    response = client.get(
        f"/api/departments/{department['id']}/employees",
    )

    assert response.status_code == 200
    assert response.json()[0]["employee_id"] == "EMP-001"
