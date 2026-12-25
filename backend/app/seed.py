from datetime import date, time, timedelta
from decimal import Decimal

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.database.session import SessionLocal
from app.models import (
    Attendance,
    AttendanceStatus,
    Department,
    DepartmentStatus,
    Employee,
    EmployeeStatus,
    EmploymentType,
    Gender,
    LeaveRequest,
    LeaveStatus,
    LeaveType,
    User,
    UserRole,
)


SECOND_ADMIN_EMAIL = "admin2@workhive.test"
HR_EMAILS = tuple(f"hr{index:02d}@workhive.test" for index in range(1, 5))
EMPLOYEE_EMAILS = tuple(
    f"employee{index:03d}@workhive.test" for index in range(1, 26)
)
DEV_PASSWORD_PLACEHOLDER = "SET_A_UNIQUE_PASSWORD_HERE"

DEPARTMENT_DATA = (
    ("Engineering", "Builds and maintains WorkHive products."),
    ("People & Culture", "Supports people operations and development."),
    ("Operations", "Coordinates day-to-day business operations."),
    ("Finance", "Manages financial planning and reporting."),
    ("Customer Success", "Supports customers and product adoption."),
    ("Sales", "Builds customer relationships and growth."),
)
EMPLOYEE_NAMES = (
    ("Amina", "Khan"),
    ("Liam", "Chen"),
    ("Nora", "Patel"),
    ("Ethan", "Brooks"),
    ("Maya", "Singh"),
    ("Noah", "Garcia"),
    ("Zara", "Ali"),
    ("Oliver", "Wong"),
    ("Priya", "Shah"),
    ("Lucas", "Martin"),
    ("Leila", "Hassan"),
    ("Daniel", "Kim"),
    ("Sofia", "Reed"),
    ("Arjun", "Mehta"),
    ("Chloe", "Turner"),
    ("Omar", "Rahman"),
    ("Isla", "Bennett"),
    ("Mateo", "Rivera"),
    ("Anika", "Das"),
    ("Eli", "Morgan"),
    ("Layla", "Ahmed"),
    ("Jack", "Foster"),
    ("Mei", "Lin"),
    ("Sam", "Parker"),
    ("Riya", "Nair"),
)
DEPARTMENT_DESIGNATIONS = (
    "Software Engineer",
    "People Operations Specialist",
    "Operations Analyst",
    "Financial Analyst",
    "Customer Success Associate",
    "Account Executive",
)


def seed_initial_admin(
    db: Session,
    email: str,
    password: str,
    full_name: str,
) -> User:
    """Create the initial administrator if it does not exist."""

    with db.begin():
        existing_user = db.scalar(select(User).where(User.email == email))
        if existing_user is not None:
            return existing_user

        user = User(
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            role=UserRole.admin,
            is_active=True,
        )
        db.add(user)
        db.flush()
        return user


def _get_or_create_user(
    db: Session,
    email: str,
    password: str,
    full_name: str,
    role: UserRole,
) -> User:
    user = db.scalar(select(User).where(User.email == email))
    if user is not None:
        if user.role is not role:
            raise ValueError(f"Development account {email} has an unexpected role.")
        user.full_name = full_name
        user.is_active = True
        return user

    user = User(
        email=email,
        password_hash=hash_password(password),
        full_name=full_name,
        role=role,
        is_active=True,
    )
    db.add(user)
    return user


def _business_days_before(end_date: date, count: int) -> list[date]:
    days: list[date] = []
    current = end_date
    while len(days) < count:
        if current.weekday() < 5:
            days.append(current)
        current -= timedelta(days=1)
    return list(reversed(days))


def _seed_employee_profiles(
    db: Session,
    employee_users: list[User],
    departments: list[Department],
    today: date,
) -> list[Employee]:
    employees: list[Employee] = []
    for index, user in enumerate(employee_users, start=1):
        first_name, last_name = EMPLOYEE_NAMES[index - 1]
        department_index = (index - 1) % len(departments)
        employee_code = f"WH-EMP-{index:03d}"
        existing_matches = db.scalars(
            select(Employee).where(
                or_(
                    Employee.employee_id == employee_code,
                    Employee.email == user.email,
                )
            )
        ).all()
        if len(existing_matches) > 1:
            raise ValueError(f"Conflicting development profile for {user.email}.")

        values = {
            "user_id": user.id,
            "first_name": first_name,
            "last_name": last_name,
            "email": user.email,
            "phone_number": f"555{index:07d}",
            "gender": tuple(Gender)[(index - 1) % len(Gender)],
            "date_of_birth": today - timedelta(days=(25 + index % 20) * 365),
            "address": f"{100 + index} WorkHive Way",
            "department_id": departments[department_index].id,
            "designation": DEPARTMENT_DESIGNATIONS[department_index],
            "joining_date": today - timedelta(days=90 + index * 11),
            "employment_type": tuple(EmploymentType)[
                (index - 1) % len(EmploymentType)
            ],
            "salary": Decimal("48000.00") + Decimal(index * 1250),
            "status": EmployeeStatus.active,
        }

        employee = existing_matches[0] if existing_matches else None
        if employee is not None:
            if (
                employee.employee_id != employee_code
                or employee.email != user.email
                or employee.user_id not in (None, user.id)
            ):
                raise ValueError(f"Conflicting development profile for {user.email}.")
            for field, value in values.items():
                setattr(employee, field, value)
        else:
            employee = Employee(employee_id=employee_code, **values)
            db.add(employee)
        employees.append(employee)

    db.flush()
    return employees


def _seed_attendance(
    db: Session,
    employees: list[Employee],
    today: date,
) -> None:
    employee_ids = [employee.id for employee in employees]
    existing_keys = {
        (employee_id, attendance_date)
        for employee_id, attendance_date in db.execute(
            select(Attendance.employee_id, Attendance.attendance_date).where(
                Attendance.employee_id.in_(employee_ids)
            )
        )
    }

    records: list[Attendance] = []
    attendance_dates = _business_days_before(today - timedelta(days=1), 20)
    for employee_index, employee in enumerate(employees):
        for day_index, attendance_date in enumerate(attendance_dates):
            key = (employee.id, attendance_date)
            if key in existing_keys:
                continue

            status_index = (employee_index + day_index) % 12
            if status_index == 0:
                status = AttendanceStatus.absent
                check_in = None
                check_out = None
                total_minutes = 0
            elif status_index in (1, 2):
                status = AttendanceStatus.late
                check_in = time(9, 30)
                check_out = time(17, 30)
                total_minutes = 480
            elif status_index == 3:
                status = AttendanceStatus.half_day
                check_in = time(9, 0)
                check_out = time(13, 0)
                total_minutes = 240
            else:
                status = AttendanceStatus.present
                check_in = time(9, 0)
                check_out = time(17, 0)
                total_minutes = 480

            records.append(
                Attendance(
                    employee_id=employee.id,
                    attendance_date=attendance_date,
                    check_in=check_in,
                    check_out=check_out,
                    status=status,
                    total_minutes=total_minutes,
                    notes="WorkHive development sample",
                )
            )
    db.add_all(records)


def _seed_leave_requests(
    db: Session,
    employees: list[Employee],
    hr_users: list[User],
    today: date,
) -> None:
    employee_ids = [employee.id for employee in employees]
    existing_requests = db.scalars(
        select(LeaveRequest).where(LeaveRequest.employee_id.in_(employee_ids))
    ).all()
    requests_by_key = {
        (request.employee_id, request.reason): request
        for request in existing_requests
        if request.reason.startswith("WorkHive development sample ")
    }
    statuses = tuple(LeaveStatus)
    leave_types = tuple(LeaveType)

    for employee_index, employee in enumerate(employees):
        for request_index in range(2):
            reason = f"WorkHive development sample request {request_index + 1}"
            start_date = (
                today - timedelta(days=30 + employee_index * 3)
                if request_index == 0
                else today + timedelta(days=10 + employee_index * 2)
            )
            end_date = start_date + timedelta(
                days=1 + (employee_index + request_index) % 3
            )
            status = statuses[(employee_index + request_index) % len(statuses)]
            reviewer = (
                hr_users[(employee_index + request_index) % len(hr_users)]
                if status in (LeaveStatus.approved, LeaveStatus.rejected)
                else None
            )
            values = {
                "leave_type": leave_types[
                    (employee_index + request_index) % len(leave_types)
                ],
                "start_date": start_date,
                "end_date": end_date,
                "reason": reason,
                "status": status,
                "reviewed_by": reviewer.id if reviewer is not None else None,
                "review_notes": (
                    "Reviewed by WorkHive HR."
                    if reviewer is not None
                    else None
                ),
                "total_days": (end_date - start_date).days + 1,
            }
            request = requests_by_key.get((employee.id, reason))
            if request is None:
                db.add(LeaveRequest(employee_id=employee.id, **values))
            else:
                for field, value in values.items():
                    setattr(request, field, value)


def verify_development_data(
    db: Session,
    admin_email: str,
) -> dict[str, int]:
    """Validate seeded counts and every managed foreign-key relationship."""

    admin_emails = (admin_email, SECOND_ADMIN_EMAIL)
    user_emails = (*admin_emails, *HR_EMAILS, *EMPLOYEE_EMAILS)
    users = db.scalars(select(User).where(User.email.in_(user_emails))).all()
    users_by_email = {user.email: user for user in users}
    if len(users_by_email) != 31:
        raise RuntimeError("The WorkHive development user set is incomplete.")

    role_counts = {
        role: sum(user.role is role for user in users)
        for role in (UserRole.admin, UserRole.hr, UserRole.employee)
    }
    if role_counts != {
        UserRole.admin: 2,
        UserRole.hr: 4,
        UserRole.employee: 25,
    }:
        raise RuntimeError("The WorkHive development role counts are invalid.")

    employee_user_ids = {
        users_by_email[email].id for email in EMPLOYEE_EMAILS
    }
    employee_users_by_id = {
        users_by_email[email].id: users_by_email[email]
        for email in EMPLOYEE_EMAILS
    }
    employee_profiles = db.scalars(
        select(Employee).where(Employee.user_id.in_(employee_user_ids))
    ).all()
    if len(employee_profiles) != 25 or any(
        profile.user_id not in employee_user_ids
        or profile.email != employee_users_by_id[profile.user_id].email
        for profile in employee_profiles
    ):
        raise RuntimeError("The WorkHive employee profiles are not fully linked.")

    employee_ids = {employee.id for employee in employee_profiles}
    if any(
        employee.reporting_manager_id not in employee_ids
        for employee in employee_profiles
        if employee.reporting_manager_id is not None
    ):
        raise RuntimeError("A WorkHive reporting manager is not a seeded employee.")
    if any(
        employee.reporting_manager_id == employee.id
        for employee in employee_profiles
    ):
        raise RuntimeError("A WorkHive employee cannot report to themself.")

    departments = db.scalars(
        select(Department).where(
            Department.name.in_([name for name, _ in DEPARTMENT_DATA])
        )
    ).all()
    employees_by_id = {employee.id: employee for employee in employee_profiles}
    department_ids = {department.id for department in departments}
    if len(departments) != len(DEPARTMENT_DATA) or any(
        department.head_employee_id not in employee_ids
        or employees_by_id[department.head_employee_id].department_id
        != department.id
        for department in departments
    ):
        raise RuntimeError("A WorkHive department is missing its employee head.")
    if any(
        employee.department_id not in department_ids
        or (
            employee.reporting_manager_id is not None
            and employees_by_id[
                employee.reporting_manager_id
            ].department_id
            != employee.department_id
        )
        for employee in employee_profiles
    ):
        raise RuntimeError("A WorkHive employee department relationship is invalid.")

    attendance_count = db.scalar(
        select(func.count())
        .select_from(Attendance)
        .where(Attendance.employee_id.in_(employee_ids))
    )
    attendance_statuses = set(
        db.scalars(
            select(Attendance.status).where(
                Attendance.employee_id.in_(employee_ids)
            )
        ).all()
    )
    if (
        attendance_count < 300
        or attendance_statuses != set(AttendanceStatus)
    ):
        raise RuntimeError("The WorkHive attendance history is incomplete.")

    leave_requests = db.scalars(
        select(LeaveRequest).where(LeaveRequest.employee_id.in_(employee_ids))
    ).all()
    sample_leave_requests = [
        request
        for request in leave_requests
        if request.reason.startswith("WorkHive development sample ")
    ]
    if (
        len(sample_leave_requests) < 40
        or {request.status for request in sample_leave_requests} != set(LeaveStatus)
    ):
        raise RuntimeError("The WorkHive leave request data is incomplete.")

    hr_user_ids = {
        users_by_email[email].id for email in HR_EMAILS
    }
    if any(
        (
            request.status in (LeaveStatus.approved, LeaveStatus.rejected)
            and request.reviewed_by is None
        )
        or (
            request.reviewed_by is not None
            and request.reviewed_by not in hr_user_ids
        )
        for request in sample_leave_requests
    ):
        raise RuntimeError("A reviewed leave request has an invalid HR reviewer.")

    return {
        "admins": role_counts[UserRole.admin],
        "hr_users": role_counts[UserRole.hr],
        "employee_users": role_counts[UserRole.employee],
        "employee_profiles": len(employee_profiles),
        "departments": len(departments),
        "attendance_records": attendance_count,
        "leave_requests": len(sample_leave_requests),
    }


def seed_development_data(
    db: Session,
    password: str,
    admin_email: str = "admin@workhive.test",
    admin_full_name: str = "WorkHive Administrator",
) -> dict[str, int]:
    """Idempotently create the WorkHive development dataset atomically."""

    if len(password) < 12:
        raise ValueError("DEV_SEED_PASSWORD must contain at least 12 characters.")

    if admin_email in (SECOND_ADMIN_EMAIL, *HR_EMAILS, *EMPLOYEE_EMAILS):
        raise ValueError("SEED_ADMIN_EMAIL conflicts with a development account.")

    today = date.today()
    with db.begin():
        for email, name in (
            (admin_email, admin_full_name),
            (SECOND_ADMIN_EMAIL, "WorkHive Administrator Two"),
        ):
            _get_or_create_user(
                db,
                email,
                password,
                name,
                UserRole.admin,
            )
        hr_users = [
            _get_or_create_user(
                db,
                email,
                password,
                f"WorkHive HR Manager {index}",
                UserRole.hr,
            )
            for index, email in enumerate(HR_EMAILS, start=1)
        ]
        employee_users = [
            _get_or_create_user(
                db,
                email,
                password,
                " ".join(EMPLOYEE_NAMES[index - 1]),
                UserRole.employee,
            )
            for index, email in enumerate(EMPLOYEE_EMAILS, start=1)
        ]
        db.flush()

        departments: list[Department] = []
        for name, description in DEPARTMENT_DATA:
            department = db.scalar(
                select(Department).where(Department.name == name)
            )
            if department is None:
                department = Department(
                    name=name,
                    description=description,
                    status=DepartmentStatus.active,
                )
                db.add(department)
            else:
                department.description = description
                department.status = DepartmentStatus.active
            departments.append(department)
        db.flush()

        employees = _seed_employee_profiles(
            db,
            employee_users,
            departments,
            today,
        )
        for department_index, department in enumerate(departments):
            head = employees[department_index]
            department.head_employee_id = head.id
            for employee in employees:
                if employee.department_id == department.id:
                    employee.reporting_manager_id = (
                        None if employee.id == head.id else head.id
                    )

        _seed_attendance(db, employees, today)
        _seed_leave_requests(db, employees, hr_users, today)
        db.flush()

        return verify_development_data(db, admin_email)


def main() -> None:
    """Seed development data locally or bootstrap one non-development admin."""

    settings = get_settings()

    if settings.environment.casefold() == "development":
        password = settings.dev_seed_password
        if (
            password is None
            or password == DEV_PASSWORD_PLACEHOLDER
            or len(password) < 12
        ):
            raise RuntimeError(
                "Set a unique DEV_SEED_PASSWORD of at least 12 characters "
                "in backend/.env."
            )

        admin_email = (
            str(settings.seed_admin_email)
            if settings.seed_admin_email is not None
            else "admin@workhive.test"
        )
        with SessionLocal() as db:
            counts = seed_development_data(
                db=db,
                password=password,
                admin_email=admin_email,
                admin_full_name=settings.seed_admin_full_name,
            )
        print(f"WorkHive development data verified: {counts}")
        return

    if (
        settings.seed_admin_email is None
        or settings.seed_admin_password is None
        or settings.seed_admin_password == DEV_PASSWORD_PLACEHOLDER
        or len(settings.seed_admin_password) < 12
    ):
        raise RuntimeError(
            "SEED_ADMIN_EMAIL and SEED_ADMIN_PASSWORD must be configured "
            "outside development.",
        )

    with SessionLocal() as db:
        seed_initial_admin(
            db=db,
            email=str(settings.seed_admin_email),
            password=settings.seed_admin_password,
            full_name=settings.seed_admin_full_name,
        )


if __name__ == "__main__":
    main()
