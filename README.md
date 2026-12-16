# Employee Management System

[![Angular](https://img.shields.io/badge/Angular-22-DD0031?logo=angular&logoColor=white)](https://angular.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.128+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![MySQL](https://img.shields.io/badge/MySQL-8-4479A1?logo=mysql&logoColor=white)](https://www.mysql.com/)
[![License](https://img.shields.io/badge/License-Not%20Specified-lightgrey)](#license)

A full-stack Employee Management System for administering employees,
departments, and user profiles. The project combines an Angular 22
single-page application with a modular FastAPI backend and a MySQL database.

**Repository:** [Ajmal-Basha/employee-management-system](https://github.com/Ajmal-Basha/employee-management-system)

## Table of Contents

- [Project Status](#project-status)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [Project Architecture](#project-architecture)
- [Getting Started](#getting-started)
- [API Reference](#api-reference)
- [Testing](#testing)
- [Development Roadmap](#development-roadmap)
- [Security](#security)
- [Author](#author)

## Project Status

The current implementation provides end-to-end authentication, protected
dashboard views, employee administration, department administration, and
self-service employee profiles.

| Phase | Status | Scope |
| --- | --- | --- |
| Environment and backend foundation | Complete | FastAPI, MySQL, SQLAlchemy, Alembic |
| Angular application foundation | Complete | Routing, layout, standalone components |
| Shared UI architecture | Complete | Reusable components and responsive styles |
| Authentication | Complete | JWT, guards, interceptor, roles, session persistence |
| Dashboard | Complete | Summary cards, attendance view, department distribution |
| Employee management | Complete | CRUD, filtering, sorting, pagination, validation |
| Department management | Complete | CRUD, department heads, employee view, safe deletion |
| Employee profile | Complete | Authenticated profile get/update workflow |
| Attendance management | Complete | Check-in/out, daily status, and attendance records |
| Leave management | Planned | Leave requests and approval workflow |

## Key Features

### Authentication and authorization

- JWT-based login and bearer-token authentication
- bcrypt password hashing
- Admin, HR, and Employee roles
- Protected routes and role-based route guards
- Browser session persistence and login return URLs
- Stateless logout and authenticated current-user endpoint

### Dashboard

- Protected summary API
- Employee, department, attendance, and leave summary values
- Attendance statistics and department distribution endpoints
- Responsive summary cards
- Loading, error, retry, and empty states

### Employee management

- Create, view, edit, search, filter, sort, paginate, and deactivate employees
- Employee ID and email uniqueness
- Department assignment and reporting-manager relationship
- Reactive forms with frontend and backend validation
- Confirmation and API error handling
- Admin/HR authorization

### Department management

- Department CRUD operations
- Search, status filtering, sorting, and pagination
- Department-head assignment
- Department employee count and employee view
- Safe deletion for departments with assigned employees
- Department details and create/edit workflows

### Employee profile

- Authenticated own-profile view and update
- Permitted updates for phone, birth date, address, and photo
- Loading, error, success, and validation states

### Attendance management

- Employee check-in and check-out
- Linked employee-profile validation
- Daily attendance status and worked-time calculation
- Late, present, and half-day status classification
- Admin/HR attendance record listing
- Attendance date filtering
- Admin manual attendance record creation

### Application architecture

- Standalone Angular components and lazy-loaded feature routes
- Angular signals and typed reactive forms
- Typed HttpClient services and a centralized auth interceptor
- Modular FastAPI endpoints, schemas, repositories, and services
- Pydantic models and SQLAlchemy ORM
- Alembic database migrations
- In-memory test database for backend endpoint tests

## Technology Stack

### Frontend

| Technology | Purpose |
| --- | --- |
| Angular 22 | Single-page application framework |
| TypeScript | Typed frontend implementation |
| Angular Router | Feature routing and route guards |
| Reactive Forms | Data entry and validation |
| RxJS | Reactive data flows |
| Bootstrap 5 | Responsive UI components |
| Bootstrap Icons | Interface iconography |
| Vitest | Frontend unit and component tests |

### Backend

| Technology | Purpose |
| --- | --- |
| Python 3.11+ | Backend runtime |
| FastAPI | REST API framework |
| Pydantic | Request and response validation |
| SQLAlchemy | Database ORM |
| Alembic | Schema migrations |
| PyMySQL | MySQL database driver |
| python-jose | JWT handling |
| passlib/bcrypt | Password hashing |
| pytest / HTTPX | Backend and API testing |

### Database

- MySQL 8
- UTF-8 (utf8mb4) character encoding

## Project Architecture

```text
Employee_Management_System/
├── frontend/
│   ├── src/app/
│   │   ├── core/
│   │   │   ├── guards/
│   │   │   ├── interceptors/
│   │   │   ├── models/
│   │   │   └── services/
│   │   ├── features/
│   │   │   ├── auth/
│   │   │   ├── dashboard/
│   │   │   ├── employees/
│   │   │   ├── departments/
│   │   │   ├── profile/
│   │   │   ├── attendance/
│   │   │   ├── leaves/
│   │   │   └── reports/
│   │   └── shared/
│   ├── angular.json
│   └── package.json
├── backend/
│   ├── alembic/
│   │   └── versions/
│   ├── app/
│   │   ├── api/endpoints/
│   │   ├── core/
│   │   ├── database/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   └── services/
│   ├── tests/
│   ├── .env.example
│   └── requirements.txt
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Windows 10 or Windows 11
- Node.js 24 or newer
- npm 11 or newer
- Angular CLI 22
- Python 3.11 or newer
- MySQL 8
- Git

### 1. Clone the repository

```powershell
git clone https://github.com/Ajmal-Basha/employee-management-system.git
cd employee-management-system
```

### 2. Configure the backend

Create the Python virtual environment:

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install --upgrade pip
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

Create the MySQL database:

```sql
CREATE DATABASE employee_management
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER 'ems_user'@'localhost'
  IDENTIFIED BY 'change-me';

GRANT ALL PRIVILEGES ON employee_management.*
  TO 'ems_user'@'localhost';

FLUSH PRIVILEGES;
```

Create the environment file:

```powershell
Copy-Item backend\.env.example backend\.env
```

Update `backend\.env` with the database password, JWT secret, and initial
administrator credentials. Use a long random JWT secret and never commit
the environment file.

Apply migrations:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m alembic upgrade head
Set-Location ..
```

Seed the initial administrator:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m app.seed
Set-Location ..
```

### 3. Start the backend

```powershell
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload
```

The backend is available at:

- API: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

### 4. Configure and start the frontend

```powershell
Set-Location frontend
npm install
npm start
```

Open `http://localhost:4200`. The Angular development server forwards `/api`
requests to FastAPI through `proxy.conf.json`.

After authentication, the root route redirects to `/dashboard`. Users who are
not signed in are redirected to `/login`.

## API Reference

### System

```text
GET /health
```

### Authentication

```text
POST /api/auth/login
GET  /api/auth/me
POST /api/auth/logout
```

### Dashboard

```text
GET /api/dashboard/summary
GET /api/dashboard/attendance
GET /api/dashboard/department-statistics
```

Dashboard endpoints require an authenticated Admin or HR role.

### Employees

```text
GET    /api/employees
GET    /api/employees/{id}
POST   /api/employees
PUT    /api/employees/{id}
DELETE /api/employees/{id}

GET    /api/employees/me
PUT    /api/employees/me
```

Administrative employee endpoints require an authenticated Admin or HR role.
The profile endpoints are available to an authenticated account linked to an
employee record.

### Departments

```text
GET    /api/departments
GET    /api/departments/{id}
GET    /api/departments/{id}/employees
POST   /api/departments
PUT    /api/departments/{id}
DELETE /api/departments/{id}
```

Department endpoints require an authenticated Admin or HR role.

### Attendance

```text
GET  /api/attendance/me/today
POST /api/attendance/me/check-in
POST /api/attendance/me/check-out
GET  /api/attendance
POST /api/attendance
PUT  /api/attendance/{attendance_id}
```

Employee self-service endpoints require an authenticated linked employee
profile. Record listing and manual administration require an Admin or HR role.

Interactive API documentation is available through Swagger UI at
`/docs` and ReDoc at `/redoc`.

## Testing

Current verification status:

- Backend: 56 tests passing
- Frontend: 91 tests passing
- Angular production build: successful

### Run backend tests

From the project root:

```powershell
backend\.venv\Scripts\python.exe -m pytest backend\tests -q
```

Backend coverage includes authentication, authorization, dashboard contracts,
user and employee models, employee and department CRUD, safe department
deletion, employee profile updates, migrations, password hashing, JWT handling,
and seed behavior.

### Run frontend tests

From `frontend/`:

```powershell
npm test -- --watch=false
```

### Create a frontend production build

From `frontend/`:

```powershell
npm run build
```

## Development Roadmap

- Implement leave requests, balances, approvals, and calendar views
- Extend dashboard aggregation with live attendance and leave data
- Add reports and downloadable analytics
- Add production deployment configuration and CI/CD

## Security

- Never commit `backend/.env` or database credentials
- Use a strong, randomly generated JWT secret
- Replace development database and seed passwords
- Restrict CORS origins to trusted frontend domains
- Enforce HTTPS and secure cookie/session practices in production
- Rotate exposed credentials immediately
- Restrict MySQL access to required application hosts

## Development Workflow

- `main` is the primary branch
- Feature branches use conventional, focused changes
- Conventional commits are used for implementation and documentation history
- Pull Requests are used before merging feature work

Example:

```text
feature/attendance-management
feat: implement attendance tracking
```

## License

License information has not yet been specified for this repository.

## Author

**Ajmal Basha**

- GitHub: [@Ajmal-Basha](https://github.com/Ajmal-Basha)
- Repository: [employee-management-system](https://github.com/Ajmal-Basha/employee-management-system)
