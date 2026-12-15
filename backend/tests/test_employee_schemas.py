from datetime import date

from pydantic import ValidationError
import pytest

from app.schemas.employee import EmployeeCreate, EmployeeUpdate


def valid_employee_data() -> dict:
    return {
        "employee_id": "EMP-001",
        "first_name": "Amina",
        "last_name": "Khan",
        "email": "amina@example.com",
        "phone_number": "9876543210",
        "gender": "female",
        "department_id": 1,
        "designation": "Software Engineer",
        "joining_date": date(2026, 1, 15),
        "employment_type": "full_time",
        "salary": "50000.00",
        "status": "active",
    }


def test_employee_create_accepts_valid_data() -> None:
    employee = EmployeeCreate(**valid_employee_data())

    assert employee.employee_id == "EMP-001"
    assert employee.email == "amina@example.com"
    assert employee.phone_number == "9876543210"


def test_employee_create_rejects_invalid_phone() -> None:
    data = valid_employee_data()
    data["phone_number"] = "123"

    with pytest.raises(ValidationError):
        EmployeeCreate(**data)


def test_employee_create_rejects_non_positive_salary() -> None:
    data = valid_employee_data()
    data["salary"] = "0"

    with pytest.raises(ValidationError):
        EmployeeCreate(**data)


def test_employee_create_rejects_birth_date_after_joining() -> None:
    data = valid_employee_data()
    data["date_of_birth"] = date(2026, 2, 1)

    with pytest.raises(ValidationError):
        EmployeeCreate(**data)


def test_employee_update_allows_partial_updates() -> None:
    update = EmployeeUpdate(
        designation="Senior Software Engineer",
        salary="65000.00",
    )

    assert update.designation == "Senior Software Engineer"
    assert update.salary == 65000
