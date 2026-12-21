from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.authorization import require_roles
from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models.leave import LeaveStatus
from app.models.user import User, UserRole
from app.schemas.leave import LeaveRequestCreate, LeaveRequestListResponse, LeaveRequestResponse, LeaveReview
from app.services.leave import LeaveConflictError, LeaveNotFoundError, LeaveService, LeaveValidationError


router = APIRouter()
management_roles = require_roles(UserRole.admin, UserRole.hr)


def _get_service(db: Session = Depends(get_db)) -> LeaveService:
    return LeaveService(db)


def _response(record) -> LeaveRequestResponse:
    employee = record.employee
    return LeaveRequestResponse(
        id=record.id,
        employee_id=record.employee_id,
        employee_name=f"{employee.first_name} {employee.last_name}",
        employee_code=employee.employee_id,
        leave_type=record.leave_type,
        start_date=record.start_date,
        end_date=record.end_date,
        reason=record.reason,
        status=record.status,
        reviewed_by=record.reviewed_by,
        review_notes=record.review_notes,
        total_days=record.total_days,
    )


@router.post("/me", response_model=LeaveRequestResponse, status_code=status.HTTP_201_CREATED)
def create_leave(request: LeaveRequestCreate, current_user: User = Depends(get_current_user), service: LeaveService = Depends(_get_service)):
    try:
        employee = service.get_employee_by_user(current_user.id)
        return _response(service.create(employee, request))
    except LeaveNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except LeaveConflictError as error:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(error)) from error
    except LeaveValidationError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(error)) from error


@router.get("/me", response_model=LeaveRequestListResponse)
def list_my_leaves(
    leave_status: LeaveStatus | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=100, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    service: LeaveService = Depends(_get_service),
):
    employee = service.get_employee_by_user(current_user.id)
    items, total = service.list(employee_id=employee.id, leave_status=leave_status, page=page, page_size=page_size)
    return LeaveRequestListResponse(items=[_response(item) for item in items], total=total, page=page, page_size=page_size)


@router.get("", response_model=LeaveRequestListResponse)
def list_leaves(
    employee_id: int | None = Query(default=None, gt=0),
    leave_status: LeaveStatus | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    service: LeaveService = Depends(_get_service),
    current_user: User = Depends(management_roles),
):
    items, total = service.list(employee_id=employee_id, leave_status=leave_status, page=page, page_size=page_size)
    return LeaveRequestListResponse(items=[_response(item) for item in items], total=total, page=page, page_size=page_size)


@router.post("/{leave_id}/approve", response_model=LeaveRequestResponse)
def approve_leave(leave_id: int, request: LeaveReview, current_user: User = Depends(management_roles), service: LeaveService = Depends(_get_service)):
    try:
        return _response(service.review(leave_id, current_user.id, LeaveStatus.approved, request.review_notes))
    except LeaveNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except LeaveValidationError as error:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(error)) from error


@router.post("/{leave_id}/reject", response_model=LeaveRequestResponse)
def reject_leave(leave_id: int, request: LeaveReview, current_user: User = Depends(management_roles), service: LeaveService = Depends(_get_service)):
    try:
        return _response(service.review(leave_id, current_user.id, LeaveStatus.rejected, request.review_notes))
    except LeaveNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except LeaveValidationError as error:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(error)) from error


@router.post("/{leave_id}/cancel", response_model=LeaveRequestResponse)
def cancel_leave(leave_id: int, current_user: User = Depends(get_current_user), service: LeaveService = Depends(_get_service)):
    try:
        employee = service.get_employee_by_user(current_user.id)
        return _response(service.cancel(leave_id, employee))
    except LeaveNotFoundError as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except LeaveValidationError as error:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(error)) from error
