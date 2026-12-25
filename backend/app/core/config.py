from functools import lru_cache
from pathlib import Path

from pydantic import EmailStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_name: str = "WorkHive – Employee Management System"
    environment: str = "development"
    debug: bool = True
    api_v1_prefix: str = "/api"

    db_host: str = "127.0.0.1"
    db_port: int = 3306
    db_user: str = "ems_user"
    db_password: str = "change-me"
    db_name: str = "employee_management"

    jwt_secret_key: str = "replace-with-a-long-random-secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    seed_admin_email: EmailStr | None = None
    seed_admin_password: str | None = None
    seed_admin_full_name: str = "System Administrator"
    dev_seed_password: str | None = None

    cors_origins: str = "http://localhost:4200"

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        """Return configured CORS origins as a list."""

        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]

    @property
    def database_url(self) -> URL:
        """Build the SQLAlchemy MySQL connection URL."""

        return URL.create(
            "mysql+pymysql",
            username=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )


@lru_cache
def get_settings() -> Settings:
    """Return a cached settings instance."""

    return Settings()
