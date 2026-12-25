from unittest.mock import Mock

from sqlalchemy.engine import URL
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.database import session as database_session


def test_database_url_is_built_from_settings() -> None:
    settings = Settings(
        db_host="localhost",
        db_port=3307,
        db_user="ems_test",
        db_password="test-password",
        db_name="ems_test",
    )

    database_url = settings.database_url

    assert isinstance(database_url, URL)
    assert database_url.drivername == "mysql+pymysql"
    assert database_url.host == "localhost"
    assert database_url.port == 3307
    assert database_url.username == "ems_test"
    assert database_url.password == "test-password"
    assert database_url.database == "ems_test"


def test_default_application_metadata_uses_workhive_brand() -> None:
    settings = Settings(_env_file=None)

    assert settings.app_name == "WorkHive – Employee Management System"


def test_get_db_yields_and_closes_a_session(monkeypatch) -> None:
    fake_session = Mock(spec=Session)
    monkeypatch.setattr(
        database_session,
        "SessionLocal",
        lambda: fake_session,
    )

    db_generator = database_session.get_db()
    session = next(db_generator)

    assert session is fake_session

    try:
        db_generator.send(None)
    except StopIteration:
        pass

    fake_session.close.assert_called_once_with()
