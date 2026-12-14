import subprocess
import sys
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[1]


def test_alembic_offline_sql_creates_users_table() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "alembic",
            "upgrade",
            "head",
            "--sql",
        ],
        cwd=BACKEND_DIR,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "CREATE TABLE users" in result.stdout
    assert "ix_users_email" in result.stdout
    assert "CREATE TABLE departments" in result.stdout
    assert "CREATE TABLE employees" in result.stdout
    assert "head_employee_id" in result.stdout
