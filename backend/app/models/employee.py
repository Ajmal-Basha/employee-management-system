from datetime import date, datetime
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    Enum as SqlEnum,
    ForeignKey,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.department import Department
    from app.models.user import User


class Gender(str, Enum):
    """Supported gender values."""

    male = "male"
    female = "female"
    non_binary = "non_binary"
    prefer_not_to_say = "prefer_not_to_say"


class EmploymentType(str, Enum):
    """Employment contract type."""

    full_time = "full_time"
    part_time = "part_time"
    contract = "contract"
    intern = "intern"


class EmployeeStatus(str, Enum):
    """Employee account status."""

    active = "active"
    inactive = "inactive"


class Employee(Base):
    """Organization employee profile."""

    __tablename__ = "employees"
    __table_args__ = (
        CheckConstraint(
            "salary >= 0",
            name="ck_employees_salary_non_negative",
        ),
        CheckConstraint(
            "length(phone_number) = 10",
            name="ck_employees_phone_10_digits",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    employee_id: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        unique=True,
        nullable=True,
        index=True,
    )
    first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    last_name: Mapped[str] = mapped_column(String(80), nullable=False)
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )
    phone_number: Mapped[str] = mapped_column(String(10), nullable=False)
    gender: Mapped[Gender] = mapped_column(
        SqlEnum(
            Gender,
            native_enum=False,
            values_callable=lambda enum: [member.value for member in enum],
        ),
        nullable=False,
    )
    date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    profile_photo_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )
    department_id: Mapped[int] = mapped_column(
        ForeignKey("departments.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    designation: Mapped[str] = mapped_column(String(120), nullable=False)
    joining_date: Mapped[date] = mapped_column(Date, nullable=False)
    employment_type: Mapped[EmploymentType] = mapped_column(
        SqlEnum(
            EmploymentType,
            native_enum=False,
            values_callable=lambda enum: [member.value for member in enum],
        ),
        nullable=False,
    )
    salary: Mapped[float] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )
    status: Mapped[EmployeeStatus] = mapped_column(
        SqlEnum(
            EmployeeStatus,
            native_enum=False,
            values_callable=lambda enum: [member.value for member in enum],
        ),
        nullable=False,
        default=EmployeeStatus.active,
        server_default=EmployeeStatus.active.value,
        index=True,
    )
    reporting_manager_id: Mapped[int | None] = mapped_column(
        ForeignKey("employees.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    department: Mapped["Department"] = relationship(
        back_populates="employees",
        foreign_keys="Employee.department_id",
    )
    user: Mapped["User | None"] = relationship()
    reporting_manager: Mapped["Employee | None"] = relationship(
        remote_side="Employee.id",
        back_populates="direct_reports",
        foreign_keys="Employee.reporting_manager_id",
    )
    direct_reports: Mapped[list["Employee"]] = relationship(
        back_populates="reporting_manager",
        foreign_keys="Employee.reporting_manager_id",
    )
    department_head_for: Mapped["Department | None"] = relationship(
        back_populates="head_employee",
        foreign_keys="Department.head_employee_id",
    )
