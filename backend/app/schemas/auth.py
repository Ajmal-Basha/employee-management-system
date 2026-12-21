from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.user import UserRole


class LoginRequest(BaseModel):
    """Credentials accepted by the login endpoint."""

    email: EmailStr
    password: str


class AuthUserResponse(BaseModel):
    """Authenticated user returned to the frontend."""

    id: int
    email: EmailStr
    full_name: str
    role: UserRole
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class LoginResponse(BaseModel):
    """JWT and authenticated user returned by login."""

    access_token: str
    token_type: str = "bearer"
    user: AuthUserResponse


class ProfileUpdateRequest(BaseModel):
    """Profile fields editable from account settings."""

    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)


class PasswordChangeRequest(BaseModel):
    """Password change credentials."""

    current_password: str = Field(min_length=1)
    new_password: str = Field(min_length=8, max_length=128)
