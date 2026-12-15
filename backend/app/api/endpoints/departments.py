from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.core.authorization import require_roles
from app.database.session import get_db
from app.models.department import DepartmentStatus
from app.models.user import User, UserRole
from app.schemas.department import (
    DepartmentCreate,
    DepartmentListResponse,
    DepartmentResponse,
    DepartmentUpdate,
)
from app.schemas.employee import EmployeeResponse
from app.services.department import (
    DepartmentConflictError,
    DepartmentHeadNotFoundError,
    DepartmentInUseError,
    DepartmentNotFoundError,
    DepartmentService,
)


router = APIRouter()
management_roles = require_roles(UserRole.admin, UserRole.hr)


def _get_service(db: Session = Depends(get_db)) -> DepartmentService:
    return DepartmentService(db)


def _to_response(
    service: DepartmentService,
    department,
) -> DepartmentResponse:
    response = DepartmentResponse.model_validate(department)
    return response.model_copy(
        update={
            "employee_count": service.get_employee_count(department.id),
        },
    )


@router.get("", response_model=DepartmentListResponse)
def list_departments(
    search: str | None = Query(default=None),
    department_status: DepartmentStatus | None = Query(default=None),
    sort_by: Literal["name", "status", "created_at"] = Query(default="name"),
    sort_direction: Literal["asc", "desc"] = Query(default="asc"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    service: DepartmentService = Depends(_get_service),
    current_user: User = Depends(management_roles),
) -> DepartmentListResponse:
    """List departments with search, filtering, sorting, and pagination."""

    departments, total = service.list(
        search=search,
        status=department_status,
        sort_by=sort_by,
        sort_direction=sort_direction,
        page=page,
        page_size=page_size,
    )

    return DepartmentListResponse(
        items=[
            _to_response(service, department)
            for department in departments
        ],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{department_id}", response_model=DepartmentResponse)
def get_department(
    department_id: int,
    service: DepartmentService = Depends(_get_service),
    current_user: User = Depends(management_roles),
) -> DepartmentResponse:
    """Return one department by database ID."""

    try:
        department = service.get(department_id)
    except DepartmentNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    return _to_response(service, department)


@router.get(
    "/{department_id}/employees",
    response_model=list[EmployeeResponse],
)
def list_department_employees(
    department_id: int,
    service: DepartmentService = Depends(_get_service),
    current_user: User = Depends(management_roles),
) -> list[EmployeeResponse]:
    """Return employees assigned to one department."""

    try:
        employees = service.list_employees(department_id)
    except DepartmentNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    return [
        EmployeeResponse.model_validate(employee)
        for employee in employees
    ]


@router.post(
    "",
    response_model=DepartmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_department(
    request: DepartmentCreate,
    service: DepartmentService = Depends(_get_service),
    current_user: User = Depends(management_roles),
) -> DepartmentResponse:
    """Create a department."""

    try:
        department = service.create(request)
    except DepartmentConflictError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error
    except DepartmentHeadNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    return _to_response(service, department)


@router.put("/{department_id}", response_model=DepartmentResponse)
def update_department(
    department_id: int,
    request: DepartmentUpdate,
    service: DepartmentService = Depends(_get_service),
    current_user: User = Depends(management_roles),
) -> DepartmentResponse:
    """Update an existing department."""

    try:
        department = service.update(department_id, request)
    except DepartmentNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error
    except DepartmentConflictError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error
    except DepartmentHeadNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    return _to_response(service, department)


@router.delete("/{department_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_department(
    department_id: int,
    service: DepartmentService = Depends(_get_service),
    current_user: User = Depends(management_roles),
) -> Response:
    """Delete a department that has no assigned employees."""

    try:
        service.delete(department_id)
    except DepartmentNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error
    except DepartmentInUseError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error

    return Response(status_code=status.HTTP_204_NO_CONTENT)
