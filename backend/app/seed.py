from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.database.session import SessionLocal
from app.models.user import User, UserRole


def seed_initial_admin(
    db: Session,
    email: str,
    password: str,
    full_name: str,
) -> User:
    """Create the initial administrator if it does not exist."""

    existing_user = db.scalar(select(User).where(User.email == email))
    if existing_user is not None:
        return existing_user

    user = User(
        email=email,
        password_hash=hash_password(password),
        full_name=full_name,
        role=UserRole.admin,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return user


def main() -> None:
    """Seed the initial administrator from environment settings."""

    settings = get_settings()

    if settings.seed_admin_email is None or settings.seed_admin_password is None:
        raise RuntimeError(
            "SEED_ADMIN_EMAIL and SEED_ADMIN_PASSWORD must be configured.",
        )

    with SessionLocal() as db:
        seed_initial_admin(
            db=db,
            email=str(settings.seed_admin_email),
            password=settings.seed_admin_password,
            full_name=settings.seed_admin_full_name,
        )


if __name__ == "__main__":
    main()
