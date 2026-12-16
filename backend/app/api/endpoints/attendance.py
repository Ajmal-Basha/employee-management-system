from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.authorization import require_roles
from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models.attendance import AttendanceStatus
from app.models.user import User, UserRole
from app.schemas.attendance import (
    AttendanceCreate,
    AttendanceListResponse,
    AttendanceResponse,
    AttendanceUpdate,
)
from app.services.attendance import (
    AttendanceConflictError,
    AttendanceNotFoundError,
    AttendanceService,
)


router = APIRouter()
management_roles = require_roles(UserRole.admin, UserRole.hr)


def _get_service(db: Session = Depends(get_db)) -> AttendanceService:
    return AttendanceService(db)


def _response(record) -> AttendanceResponse:
    employee = record.employee
    return AttendanceResponse(
        id=record.id,
        employee_id=record.employee_id,
        employee_name=f"{employee.first_name} {employee.last_name}",
        employee_code=employee.employee_id,
        attendance_date=record.attendance_date,
        check_in=record.check_in,
        check_out=record.check_out,
        status=record.status,
        total_minutes=record.total_minutes,
        notes=record.notes,
    )


@router.get("/me/today", response_model=AttendanceResponse | None)
def get_today(
    current_user: User = Depends(get_current_user),
    service: AttendanceService = Depends(_get_service),
):
    try:
        employee = service.get_employee_by_user(current_user.id)
        record = service.get_today(employee)
        return _response(record) if record else None
    except AttendanceNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@router.post("/me/check-in", response_model=AttendanceResponse)
def check_in(
    current_user: User = Depends(get_current_user),
    service: AttendanceService = Depends(_get_service),
):
    try:
        employee = service.get_employee_by_user(current_user.id)
        return _response(service.check_in(employee))
    except AttendanceNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except AttendanceConflictError as error:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(error)) from error


@router.post("/me/check-out", response_model=AttendanceResponse)
def check_out(
    current_user: User = Depends(get_current_user),
    service: AttendanceService = Depends(_get_service),
):
    try:
        employee = service.get_employee_by_user(current_user.id)
        return _response(service.check_out(employee))
    except AttendanceNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except AttendanceConflictError as error:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(error)) from error


@router.get("", response_model=AttendanceListResponse)
def list_attendance(
    attendance_date: date | None = Query(default=None),
    employee_id: int | None = Query(default=None, gt=0),
    attendance_status: AttendanceStatus | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    service: AttendanceService = Depends(_get_service),
    current_user: User = Depends(management_roles),
):
    records, total = service.list(
        attendance_date=attendance_date,
        employee_id=employee_id,
        status=attendance_status,
        page=page,
        page_size=page_size,
    )
    return AttendanceListResponse(
        items=[_response(record) for record in records],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=AttendanceResponse, status_code=status.HTTP_201_CREATED)
def create_attendance(
    request: AttendanceCreate,
    service: AttendanceService = Depends(_get_service),
    current_user: User = Depends(management_roles),
):
    try:
        return _response(service.create(request))
    except AttendanceNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except AttendanceConflictError as error:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(error)) from error


@router.put("/{attendance_id}", response_model=AttendanceResponse)
def update_attendance(
    attendance_id: int,
    request: AttendanceUpdate,
    service: AttendanceService = Depends(_get_service),
    current_user: User = Depends(management_roles),
):
    try:
        return _response(service.update(attendance_id, request))
    except AttendanceNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=str(error)) from error
