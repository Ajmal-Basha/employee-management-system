from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.core.authorization import require_roles
from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models.employee import EmployeeStatus
from app.models.user import User, UserRole
from app.schemas.employee import (
    EmployeeCreate,
    EmployeeListResponse,
    EmployeeProfileUpdate,
    EmployeeResponse,
    EmployeeUpdate,
)
from app.services.employee import (
    EmployeeConflictError,
    EmployeeNotFoundError,
    EmployeeService,
)


router = APIRouter()
management_roles = require_roles(UserRole.admin, UserRole.hr)


def _get_service(db: Session = Depends(get_db)) -> EmployeeService:
    return EmployeeService(db)


def _not_found(error: EmployeeNotFoundError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=str(error),
    )


def _conflict(error: EmployeeConflictError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail=str(error),
    )


@router.get("", response_model=EmployeeListResponse)
def list_employees(
    search: str | None = Query(default=None),
    department_id: int | None = Query(default=None, gt=0),
    employee_status: EmployeeStatus | None = Query(default=None),
    sort_by: Literal[
        "employee_id",
        "first_name",
        "last_name",
        "email",
        "department_id",
        "joining_date",
        "salary",
        "status",
    ] = Query(default="employee_id"),
    sort_direction: Literal["asc", "desc"] = Query(default="asc"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    service: EmployeeService = Depends(_get_service),
    current_user: User = Depends(management_roles),
) -> EmployeeListResponse:
    """List employees with search, filtering, sorting, and pagination."""

    employees, total = service.list(
        search=search,
        department_id=department_id,
        status=employee_status,
        sort_by=sort_by,
        sort_direction=sort_direction,
        page=page,
        page_size=page_size,
    )

    return EmployeeListResponse(
        items=[
            EmployeeResponse.model_validate(employee)
            for employee in employees
        ],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/me", response_model=EmployeeResponse)
def get_my_employee_profile(
    current_user: User = Depends(get_current_user),
    service: EmployeeService = Depends(_get_service),
) -> EmployeeResponse:
    """Return the employee profile linked to the authenticated user."""

    try:
        employee = service.get_by_user_id(current_user.id)
    except EmployeeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    return EmployeeResponse.model_validate(employee)


@router.put("/me", response_model=EmployeeResponse)
def update_my_employee_profile(
    request: EmployeeProfileUpdate,
    current_user: User = Depends(get_current_user),
    service: EmployeeService = Depends(_get_service),
) -> EmployeeResponse:
    """Update permitted personal fields for the authenticated employee."""

    try:
        employee = service.update_profile(current_user.id, request)
    except EmployeeNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    return EmployeeResponse.model_validate(employee)


@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(
    employee_id: int,
    service: EmployeeService = Depends(_get_service),
    current_user: User = Depends(management_roles),
) -> EmployeeResponse:
    """Return one employee by database ID."""

    try:
        employee = service.get(employee_id)
    except EmployeeNotFoundError as error:
        raise _not_found(error) from error

    return EmployeeResponse.model_validate(employee)


@router.post(
    "",
    response_model=EmployeeResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_employee(
    request: EmployeeCreate,
    service: EmployeeService = Depends(_get_service),
    current_user: User = Depends(management_roles),
) -> EmployeeResponse:
    """Create an employee."""

    try:
        employee = service.create(request)
    except EmployeeConflictError as error:
        raise _conflict(error) from error

    return EmployeeResponse.model_validate(employee)


@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(
    employee_id: int,
    request: EmployeeUpdate,
    service: EmployeeService = Depends(_get_service),
    current_user: User = Depends(management_roles),
) -> EmployeeResponse:
    """Update an existing employee."""

    try:
        employee = service.update(employee_id, request)
    except EmployeeNotFoundError as error:
        raise _not_found(error) from error
    except EmployeeConflictError as error:
        raise _conflict(error) from error

    return EmployeeResponse.model_validate(employee)


@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(
    employee_id: int,
    service: EmployeeService = Depends(_get_service),
    current_user: User = Depends(management_roles),
) -> Response:
    """Delete an employee."""

    try:
        service.delete(employee_id)
    except EmployeeNotFoundError as error:
        raise _not_found(error) from error

    return Response(status_code=status.HTTP_204_NO_CONTENT)
