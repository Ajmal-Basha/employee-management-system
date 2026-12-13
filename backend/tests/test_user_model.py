from sqlalchemy import inspect

from app.database.base import Base
from app.models.user import User, UserRole


def test_user_model_metadata() -> None:
    table = User.__table__

    assert table.name == "users"
    assert table.primary_key.columns.keys() == ["id"]
    assert table.c.email.unique is True
    assert table.c.email.index is True
    assert table.c.email.nullable is False
    assert table.c.password_hash.nullable is False
    assert table.c.full_name.nullable is False
    assert table.c.role.nullable is False
    assert table.c.is_active.nullable is False


def test_user_model_defaults_and_role_values() -> None:
    user = User(
        email="admin@example.com",
        password_hash="hashed-password",
        full_name="Admin User",
        role=UserRole.admin,
    )

    assert user.email == "admin@example.com"
    assert user.role is UserRole.admin
    assert [role.value for role in UserRole] == ["admin", "hr", "employee"]
    assert User.__table__.c.role.default.arg is UserRole.employee
    assert User.__table__.c.is_active.default.arg is True


def test_user_model_is_registered_in_metadata() -> None:
    assert "users" in Base.metadata.tables
    assert inspect(User).mapper.class_ is User
