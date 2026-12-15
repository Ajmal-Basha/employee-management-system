from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.department import DepartmentStatus


class DepartmentCreate(BaseModel):
    """Request schema for creating a department."""

    name: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    status: DepartmentStatus = DepartmentStatus.active
    head_employee_id: int | None = Field(default=None, gt=0)


class DepartmentUpdate(BaseModel):
    """Request schema for updating a department."""

    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    status: DepartmentStatus | None = None
    head_employee_id: int | None = Field(default=None, gt=0)


class DepartmentResponse(BaseModel):
    """Response schema for a department."""

    id: int
    name: str
    description: str | None
    status: DepartmentStatus
    head_employee_id: int | None
    employee_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DepartmentListResponse(BaseModel):
    """Paginated department response."""

    items: list[DepartmentResponse]
    total: int
    page: int
    page_size: int
