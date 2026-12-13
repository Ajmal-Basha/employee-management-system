from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.schemas.auth import AuthUserResponse, LoginRequest, LoginResponse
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
