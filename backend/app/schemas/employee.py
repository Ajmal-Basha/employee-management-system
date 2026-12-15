from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

from app.models.employee import (
    EmployeeStatus,
    EmploymentType,
    Gender,
)


class EmployeeBase(BaseModel):
    """Fields shared by employee create and update requests."""

    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    email: EmailStr
    phone_number: str = Field(pattern=r"^\d{10}$")
    gender: Gender
    date_of_birth: date | None = None
    address: str | None = Field(default=None, max_length=2000)
    profile_photo_url: str | None = Field(default=None, max_length=500)
    department_id: int = Field(gt=0)
    designation: str = Field(min_length=1, max_length=120)
    joining_date: date
    employment_type: EmploymentType
    salary: Decimal = Field(gt=0, decimal_places=2)
    status: EmployeeStatus = EmployeeStatus.active
    reporting_manager_id: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def date_of_birth_must_be_before_joining(self) -> "EmployeeBase":
        if (
            self.date_of_birth is not None
            and self.date_of_birth >= self.joining_date
        ):
            raise ValueError("Date of birth must be before the joining date")

        return self


class EmployeeCreate(EmployeeBase):
    """Request schema for creating an employee."""

    employee_id: str = Field(min_length=1, max_length=50)
    user_id: int | None = Field(default=None, gt=0)


class EmployeeUpdate(BaseModel):
    """Request schema for updating an employee."""

    first_name: str | None = Field(default=None, min_length=1, max_length=80)
    last_name: str | None = Field(default=None, min_length=1, max_length=80)
    email: EmailStr | None = None
    phone_number: str | None = Field(default=None, pattern=r"^\d{10}$")
    gender: Gender | None = None
    date_of_birth: date | None = None
    address: str | None = Field(default=None, max_length=2000)
    profile_photo_url: str | None = Field(default=None, max_length=500)
    department_id: int | None = Field(default=None, gt=0)
    designation: str | None = Field(default=None, min_length=1, max_length=120)
    joining_date: date | None = None
    employment_type: EmploymentType | None = None
    salary: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    status: EmployeeStatus | None = None
    reporting_manager_id: int | None = Field(default=None, gt=0)


class EmployeeProfileUpdate(BaseModel):
    """Permitted fields an employee may update on their own profile."""

    phone_number: str | None = Field(default=None, pattern=r"^\d{10}$")
    date_of_birth: date | None = None
    address: str | None = Field(default=None, max_length=2000)
    profile_photo_url: str | None = Field(default=None, max_length=500)


class EmployeeResponse(EmployeeBase):
    """Response schema for an employee."""

    id: int
    employee_id: str
    user_id: int | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EmployeeListResponse(BaseModel):
    """Paginated employee response."""

    items: list[EmployeeResponse]
    total: int
    page: int
    page_size: int
