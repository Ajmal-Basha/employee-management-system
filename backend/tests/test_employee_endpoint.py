from datetime import date
from types import SimpleNamespace

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.dependencies import get_current_user
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.department import Department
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

    with TestingSessionLocal() as db:
        db.add(Department(id=1, name="Engineering"))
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


def employee_payload(employee_id: str = "EMP-001") -> dict:
    return {
        "employee_id": employee_id,
        "first_name": "Amina",
        "last_name": "Khan",
        "email": f"{employee_id.lower()}@example.com",
        "phone_number": "9876543210",
        "gender": "female",
        "department_id": 1,
        "designation": "Software Engineer",
        "joining_date": "2026-01-15",
        "employment_type": "full_time",
        "salary": "50000.00",
        "status": "active",
    }


def test_create_and_get_employee() -> None:
    create_response = client.post(
        "/api/employees",
        json=employee_payload(),
    )

    assert create_response.status_code == 201
    employee = create_response.json()
    assert employee["employee_id"] == "EMP-001"

    get_response = client.get(f"/api/employees/{employee['id']}")

    assert get_response.status_code == 200
    assert get_response.json()["email"] == "emp-001@example.com"


def test_create_employee_rejects_duplicate_employee_id() -> None:
    client.post("/api/employees", json=employee_payload())
    response = client.post("/api/employees", json=employee_payload())

    assert response.status_code == 409
    assert response.json() == {"detail": "Employee ID already exists"}


def test_create_employee_rejects_invalid_phone_number() -> None:
    payload = employee_payload()
    payload["phone_number"] = "123"

    response = client.post("/api/employees", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][-1] == "phone_number"


def test_update_and_delete_employee() -> None:
    create_response = client.post(
        "/api/employees",
        json=employee_payload(),
    )
    employee_id = create_response.json()["id"]

    update_response = client.put(
        f"/api/employees/{employee_id}",
        json={"designation": "Senior Engineer"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["designation"] == "Senior Engineer"

    delete_response = client.delete(f"/api/employees/{employee_id}")
    assert delete_response.status_code == 204

    get_response = client.get(f"/api/employees/{employee_id}")
    assert get_response.status_code == 404


def test_list_employees_supports_search_and_pagination() -> None:
    client.post("/api/employees", json=employee_payload("EMP-001"))
    client.post("/api/employees", json=employee_payload("EMP-002"))

    response = client.get(
        "/api/employees",
        params={
            "search": "EMP",
            "page": 1,
            "page_size": 1,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert body["page"] == 1
    assert body["page_size"] == 1
    assert len(body["items"]) == 1


def test_current_employee_profile_get_and_update() -> None:
    with TestingSessionLocal() as db:
        user = User(
            email="employee@example.com",
            password_hash="hashed-password",
            full_name="Employee User",
            role=UserRole.employee,
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        db.add(
            Employee(
                employee_id="EMP-PROFILE",
                user_id=user.id,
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
            ),
        )
        db.commit()
        user_id = user.id

    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
        id=user_id,
    )

    get_response = client.get("/api/employees/me")
    assert get_response.status_code == 200
    assert get_response.json()["employee_id"] == "EMP-PROFILE"

    update_response = client.put(
        "/api/employees/me",
        json={
            "phone_number": "9123456780",
            "address": "Updated address",
        },
    )
    assert update_response.status_code == 200
    assert update_response.json()["phone_number"] == "9123456780"


def test_employee_endpoint_rejects_employee_role() -> None:
    app.dependency_overrides[get_current_user] = lambda: User(
        email="employee@example.com",
        password_hash="hashed-password",
        full_name="Employee User",
        role=UserRole.employee,
        is_active=True,
    )

    response = client.get("/api/employees")

    assert response.status_code == 403
