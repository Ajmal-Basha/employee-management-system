from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.user import User, UserRole


engine = create_engine(
    "sqlite+pysqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def setup_function() -> None:
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    with TestingSessionLocal() as db:
        db.add(
            User(
                email="admin@example.com",
                password_hash=hash_password("StrongPassword123!"),
                full_name="Admin User",
                role=UserRole.admin,
                is_active=True,
            ),
        )
        db.commit()


def test_login_returns_access_token_and_user() -> None:
    response = client.post(
        "/api/auth/login",
        json={
            "email": "admin@example.com",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"]["email"] == "admin@example.com"
    assert body["user"]["role"] == "admin"


def test_login_rejects_invalid_password() -> None:
    response = client.post(
        "/api/auth/login",
        json={
            "email": "admin@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Incorrect email or password"}


def test_authenticated_user_can_read_current_profile() -> None:
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "admin@example.com",
            "password": "StrongPassword123!",
        },
    )
    token = login_response.json()["access_token"]

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == "admin@example.com"
    assert response.json()["role"] == "admin"


def test_current_profile_rejects_invalid_token() -> None:
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid or expired access token"}


def test_logout_requires_a_valid_token() -> None:
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "admin@example.com",
            "password": "StrongPassword123!",
        },
    )
    token = login_response.json()["access_token"]

    response = client.post(
        "/api/auth/logout",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 204
    assert response.content == b""


def test_logout_rejects_a_missing_token() -> None:
    response = client.post("/api/auth/logout")

    assert response.status_code == 401


def test_authenticated_user_can_update_profile() -> None:
    login_response = client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "StrongPassword123!"},
    )
    token = login_response.json()["access_token"]

    response = client.put(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
        json={"email": "new-admin@example.com", "full_name": "Updated Admin"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == "new-admin@example.com"
    assert response.json()["full_name"] == "Updated Admin"


def test_authenticated_user_can_change_password() -> None:
    login_response = client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "StrongPassword123!"},
    )
    token = login_response.json()["access_token"]

    response = client.post(
        "/api/auth/me/password",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "current_password": "StrongPassword123!",
            "new_password": "NewStrongPassword123!",
        },
    )

    assert response.status_code == 200
    assert response.json() == {"message": "Password changed successfully"}

    login_response = client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "NewStrongPassword123!"},
    )
    assert login_response.status_code == 200
