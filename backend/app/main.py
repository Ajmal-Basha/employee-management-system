from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.endpoints.auth import router as auth_router
from app.api.endpoints.attendance import router as attendance_router
from app.api.endpoints.dashboard import router as dashboard_router
from app.api.endpoints.departments import router as departments_router
from app.api.endpoints.employees import router as employees_router
from app.api.endpoints.leaves import router as leaves_router
from app.api.endpoints.reports import router as reports_router
from app.core.config import get_settings


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    debug=settings.debug,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    auth_router,
    prefix=f"{settings.api_v1_prefix}/auth",
    tags=["Authentication"],
)

app.include_router(
    attendance_router,
    prefix=f"{settings.api_v1_prefix}/attendance",
    tags=["Attendance"],
)

app.include_router(
    departments_router,
    prefix=f"{settings.api_v1_prefix}/departments",
    tags=["Departments"],
)

app.include_router(
    employees_router,
    prefix=f"{settings.api_v1_prefix}/employees",
    tags=["Employees"],
)

app.include_router(
    dashboard_router,
    prefix=f"{settings.api_v1_prefix}/dashboard",
    tags=["Dashboard"],
)
app.include_router(
    leaves_router,
    prefix=f"{settings.api_v1_prefix}/leaves",
    tags=["Leaves"],
)
app.include_router(
    reports_router,
    prefix=f"{settings.api_v1_prefix}/reports",
    tags=["Reports"],
)


@app.get("/health", tags=["System"])
def health_check() -> dict[str, str]:
    """Return a basic health response."""

    return {"status": "ok"}
