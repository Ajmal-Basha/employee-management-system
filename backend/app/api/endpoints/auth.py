from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.schemas.auth import (
    AuthUserResponse,
    LoginRequest,
    LoginResponse,
    PasswordChangeRequest,
    ProfileUpdateRequest,
)
from app.services.auth import authenticate_user


router = APIRouter()


@router.post("/login", response_model=LoginResponse)
def login(
    credentials: LoginRequest,
    db: Session = Depends(get_db),
) -> LoginResponse:
    """Authenticate a user and return a JWT access token."""

    user = authenticate_user(
        db=db,
        email=credentials.email,
        password=credentials.password,
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    return LoginResponse(
        access_token=create_access_token(subject=str(user.id)),
        user=AuthUserResponse.model_validate(user),
    )


@router.get("/me", response_model=AuthUserResponse)
def get_authenticated_user(
    current_user=Depends(get_current_user),
) -> AuthUserResponse:
    """Return the user represented by the bearer token."""

    return AuthUserResponse.model_validate(current_user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    current_user=Depends(get_current_user),
) -> Response:
    """Validate the bearer token and complete a stateless logout."""

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/me", response_model=AuthUserResponse)
def update_authenticated_user(
    request: ProfileUpdateRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AuthUserResponse:
    """Update the authenticated account's name and email."""

    existing = db.query(type(current_user)).filter(
        type(current_user).email == str(request.email),
        type(current_user).id != current_user.id,
    ).first()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email address is already in use",
        )

    current_user.email = str(request.email)
    current_user.full_name = request.full_name.strip()
    db.commit()
    db.refresh(current_user)
    return AuthUserResponse.model_validate(current_user)


@router.post("/me/password")
def change_password(
    request: PasswordChangeRequest,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Change the authenticated user's password."""

    if not verify_password(request.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )

    current_user.password_hash = hash_password(request.new_password)
    db.commit()
    return {"message": "Password changed successfully"}
