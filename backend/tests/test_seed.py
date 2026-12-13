from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import verify_password
from app.database.base import Base
from app.models.user import User, UserRole
from app.seed import seed_initial_admin


engine = create_engine(
    "sqlite+pysqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine)


def setup_function() -> None:
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


def test_seed_initial_admin_creates_an_admin() -> None:
    with TestingSessionLocal() as db:
        user = seed_initial_admin(
            db=db,
            email="admin@example.com",
            password="StrongPassword123!",
            full_name="System Administrator",
        )

        assert user.id is not None
        assert user.role is UserRole.admin
        assert verify_password("StrongPassword123!", user.password_hash)


def test_seed_initial_admin_is_idempotent() -> None:
    with TestingSessionLocal() as db:
        first = seed_initial_admin(
            db=db,
            email="admin@example.com",
            password="StrongPassword123!",
            full_name="System Administrator",
        )
        second = seed_initial_admin(
            db=db,
            email="admin@example.com",
            password="DifferentPassword123!",
            full_name="Changed Name",
        )

        assert first.id == second.id
        assert db.scalar(select(User).where(User.email == "admin@example.com"))
        assert db.scalar(select(User)).id == first.id
