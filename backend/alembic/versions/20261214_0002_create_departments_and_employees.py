"""Create departments and employees tables.

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-14

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "departments",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "status",
            sa.Enum(
                "active",
                "inactive",
                name="departmentstatus",
                native_enum=False,
            ),
            server_default="active",
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_departments_name",
        "departments",
        ["name"],
        unique=True,
    )

    op.create_table(
        "employees",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("employee_id", sa.String(length=50), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("first_name", sa.String(length=80), nullable=False),
        sa.Column("last_name", sa.String(length=80), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("phone_number", sa.String(length=10), nullable=False),
        sa.Column(
            "gender",
            sa.Enum(
                "male",
                "female",
                "non_binary",
                "prefer_not_to_say",
                name="gender",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.Column("date_of_birth", sa.Date(), nullable=True),
        sa.Column("address", sa.Text(), nullable=True),
        sa.Column("profile_photo_url", sa.String(length=500), nullable=True),
        sa.Column("department_id", sa.Integer(), nullable=False),
        sa.Column("designation", sa.String(length=120), nullable=False),
        sa.Column("joining_date", sa.Date(), nullable=False),
        sa.Column(
            "employment_type",
            sa.Enum(
                "full_time",
                "part_time",
                "contract",
                "intern",
                name="employmenttype",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.Column("salary", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "active",
                "inactive",
                name="employeestatus",
                native_enum=False,
            ),
            server_default="active",
            nullable=False,
        ),
        sa.Column("reporting_manager_id", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "salary >= 0",
            name="ck_employees_salary_non_negative",
        ),
        sa.CheckConstraint(
            "length(phone_number) = 10",
            name="ck_employees_phone_10_digits",
        ),
        sa.ForeignKeyConstraint(
            ["department_id"],
            ["departments.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["reporting_manager_id"],
            ["employees.id"],
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )
    op.create_index(
        "ix_employees_employee_id",
        "employees",
        ["employee_id"],
        unique=True,
    )
    op.create_index(
        "ix_employees_email",
        "employees",
        ["email"],
        unique=True,
    )
    op.create_index(
        "ix_employees_department_id",
        "employees",
        ["department_id"],
    )
    op.create_index(
        "ix_employees_reporting_manager_id",
        "employees",
        ["reporting_manager_id"],
    )
    op.create_index(
        "ix_employees_status",
        "employees",
        ["status"],
    )
    op.create_index(
        "ix_employees_user_id",
        "employees",
        ["user_id"],
        unique=True,
    )

    op.add_column(
        "departments",
        sa.Column("head_employee_id", sa.Integer(), nullable=True),
    )
    op.create_index(
        "ix_departments_head_employee_id",
        "departments",
        ["head_employee_id"],
    )
    op.create_foreign_key(
        "fk_departments_head_employee",
        "departments",
        "employees",
        ["head_employee_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_departments_head_employee",
        "departments",
        type_="foreignkey",
    )
    op.drop_index(
        "ix_departments_head_employee_id",
        table_name="departments",
    )
    op.drop_column("departments", "head_employee_id")

    op.drop_index("ix_employees_user_id", table_name="employees")
    op.drop_index("ix_employees_status", table_name="employees")
    op.drop_index(
        "ix_employees_reporting_manager_id",
        table_name="employees",
    )
    op.drop_index(
        "ix_employees_department_id",
        table_name="employees",
    )
    op.drop_index("ix_employees_email", table_name="employees")
    op.drop_index("ix_employees_employee_id", table_name="employees")
    op.drop_table("employees")

    op.drop_index("ix_departments_name", table_name="departments")
    op.drop_table("departments")
