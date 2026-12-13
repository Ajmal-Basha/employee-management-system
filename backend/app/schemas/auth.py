from pydantic import BaseModel, ConfigDict, EmailStr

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
