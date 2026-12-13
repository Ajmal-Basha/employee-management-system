from fastapi import HTTPException
import pytest

from app.core.authorization import require_roles
from app.models.user import User, UserRole


def test_role_dependency_allows_an_authorized_role() -> None:
    user = User(
        email="admin@example.com",
        password_hash="hashed-password",
        full_name="Admin User",
        role=UserRole.admin,
    )
    dependency = require_roles(UserRole.admin, UserRole.hr)

    assert dependency(current_user=user) is user


def test_role_dependency_rejects_an_unauthorized_role() -> None:
    user = User(
        email="employee@example.com",
        password_hash="hashed-password",
        full_name="Employee User",
        role=UserRole.employee,
    )
    dependency = require_roles(UserRole.admin)

    with pytest.raises(HTTPException) as error:
        dependency(current_user=user)

    assert error.value.status_code == 403
    assert error.value.detail == (
        "You do not have permission to perform this action"
    )
