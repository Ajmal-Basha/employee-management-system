from datetime import timedelta

from jose import JWTError
import pytest

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hashing_and_verification() -> None:
    password = "StrongPassword123!"
    password_hash = hash_password(password)

    assert password_hash != password
    assert verify_password(password, password_hash) is True
    assert verify_password("WrongPassword123!", password_hash) is False


def test_access_token_contains_subject_and_expiration() -> None:
    token = create_access_token("user@example.com")
    payload = decode_access_token(token)

    assert payload["sub"] == "user@example.com"
    assert "iat" in payload
    assert "exp" in payload


def test_expired_access_token_is_rejected() -> None:
    token = create_access_token(
        "user@example.com",
        expires_delta=timedelta(minutes=-1),
    )

    with pytest.raises(JWTError):
        decode_access_token(token)
