from collections.abc import Sequence
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.leave import LeaveRequest, LeaveStatus


class LeaveRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, leave_id: int) -> LeaveRequest | None:
        return self.db.get(LeaveRequest, leave_id)

    def has_conflict(self, employee_id: int, start_date: date, end_date: date) -> bool:
        request = self.db.scalar(
            select(LeaveRequest).where(
                LeaveRequest.employee_id == employee_id,
                LeaveRequest.status.in_([LeaveStatus.pending, LeaveStatus.approved]),
                LeaveRequest.start_date <= end_date,
                LeaveRequest.end_date >= start_date,
            )
        )
        return request is not None

    def create(self, leave: LeaveRequest) -> LeaveRequest:
        self.db.add(leave)
        self.db.commit()
        self.db.refresh(leave)
        return leave

    def update(self, leave: LeaveRequest) -> LeaveRequest:
        self.db.commit()
        self.db.refresh(leave)
        return leave

    def list(
        self,
        *,
        employee_id: int | None = None,
        leave_status: LeaveStatus | None = None,
        page: int = 1,
        page_size: int = 10,
    ) -> tuple[Sequence[LeaveRequest], int]:
        query = select(LeaveRequest)
        if employee_id is not None:
            query = query.where(LeaveRequest.employee_id == employee_id)
        if leave_status is not None:
            query = query.where(LeaveRequest.status == leave_status)

        from sqlalchemy import func
        total = self.db.scalar(select(func.count()).select_from(query.subquery())) or 0
        items = self.db.scalars(
            query.order_by(LeaveRequest.created_at.desc(), LeaveRequest.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()
        return items, total
