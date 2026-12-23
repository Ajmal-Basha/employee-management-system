# Employee Management System

I built this full-stack Employee Management System to manage employees,
departments, authentication, dashboards, employee profiles, and attendance
from one application.

The project uses Angular for the frontend and FastAPI for the backend. MySQL
is used for persistent data, with SQLAlchemy and Alembic managing the database
models and migrations.

**GitHub Repository:** [Ajmal-Basha/employee-management-system](https://github.com/Ajmal-Basha/employee-management-system)

## Project Overview

This application provides a role-based administration system with separate
experiences for Admin, HR, and Employee users.

Admin and HR users can manage employees and departments, review attendance,
and use the protected dashboard. Employees can view and update their profile
and record their daily attendance.

## Features

### Authentication

- JWT-based login
- Secure password hashing
- Browser session persistence
- Authenticated current-user API
- Protected Angular routes
- Role-based authorization for Admin, HR, and Employee users
- Bearer-token HTTP interceptor

### Dashboard

- Employee, department, attendance, and leave summary values
- Attendance statistics
- Department distribution
- Responsive summary cards and data states
- Personalized greeting and quick links to key HR modules

### User Interface and Accessibility

- Consistent enterprise-style design across the application modules
- Responsive navigation, page layouts, forms, tables, and dashboard charts
- Role-aware navigation and authenticated user information
- Keyboard focus indicators and a skip-navigation link
- Loading, empty, error, and validation states throughout the application
- See [UI/UX audit report](UI_UX_AUDIT_REPORT.md) for implementation details

### Employee Management

- Add, edit, view, and delete employees
- Search by employee ID, name, or email
- Filter by department and employee status
- Sort and paginate employee records
- Assign departments and reporting managers
- Validate employee data on both frontend and backend

### Department Management

- Create, edit, view, and delete departments
- Assign a department head
- Search, filter, sort, and paginate departments
- View employees assigned to a department
- Prevent department deletion while employees are assigned

### Employee Profile

- View the profile linked to the logged-in account
- Update permitted personal information
- Manage phone number, birth date, address, and profile photo URL
- Display loading, validation, success, and error states

### Attendance Management

- Employee check-in and check-out
- View today's attendance
- Calculate worked minutes
- Identify present, late, absent, and half-day records
- Filter attendance records by date and employee
- Allow Admin and HR users to create or update attendance records

## Technology Stack

### Frontend

- Angular 22
- TypeScript
- Angular Router
- Reactive Forms
- HttpClient and RxJS
- Angular signals
- Bootstrap 5
- Bootstrap Icons
- Vitest

### Backend

- Python 3.11+
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic
- PyMySQL
- python-jose
- passlib and bcrypt
- pytest and HTTPX

### Database

- MySQL 8

## Project Structure

```text
Employee_Management_System/
├── frontend/
│   └── src/app/
│       ├── core/
│       │   ├── guards/
│       │   ├── interceptors/
│       │   ├── models/
│       │   └── services/
│       ├── features/
│       │   ├── auth/
│       │   ├── dashboard/
│       │   ├── employees/
│       │   ├── departments/
│       │   ├── attendance/
│       │   ├── leaves/
│       │   ├── reports/
│       │   ├── profile/
│       │   └── settings/
│       └── shared/
├── backend/
│   ├── alembic/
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
└── README.md
```

## Prerequisites

- Windows 10 or 11
- Node.js 24 or newer
- npm 11 or newer
- Angular CLI 22
- Python 3.11 or newer
- MySQL 8
- Git

## Getting Started

Clone the repository:

```powershell
git clone https://github.com/Ajmal-Basha/employee-management-system.git
cd employee-management-system
```

### Backend Setup

Create a virtual environment and install dependencies:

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
```

Copy the example environment file:

```powershell
Copy-Item backend\.env.example backend\.env
```

Add the MySQL credentials, JWT secret, and initial administrator credentials
to `backend\.env`. Do not commit the real environment file.

Apply migrations:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m alembic upgrade head
Set-Location ..
```

Seed the first administrator:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m app.seed
Set-Location ..
```

Start the backend:

```powershell
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload
```

The backend is available at:

- API: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

### Frontend Setup

```powershell
Set-Location frontend
npm install
npm start
```

Open `http://localhost:4200`.

The Angular application forwards `/api` requests to the FastAPI backend
through `proxy.conf.json`.

## Docker Deployment

Create the Docker environment file and configure the database and administrator
credentials:

```powershell
Copy-Item .env.docker.example .env
```

Docker Compose requires a real JWT secret and seed administrator credentials.
Set `JWT_SECRET_KEY`, `SEED_ADMIN_EMAIL`, and `SEED_ADMIN_PASSWORD` in
`backend/.env` before starting the stack.

Start the application:

```powershell
docker compose up --build -d
```

The services are available at:

- Application: `http://localhost`
- API: `http://localhost:8000`
- Health check: `http://localhost:8000/health`

Stop the stack:

```powershell
docker compose down
```

## API Endpoints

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

### Employees

```text
GET    /api/employees
GET    /api/employees/{id}
POST   /api/employees
PUT    /api/employees/{id}
DELETE /api/employees/{id}

GET  /api/employees/me
PUT  /api/employees/me
```

### Departments

```text
GET    /api/departments
GET    /api/departments/{id}
GET    /api/departments/{id}/employees
POST   /api/departments
PUT    /api/departments/{id}
DELETE /api/departments/{id}
```

### Attendance

```text
GET  /api/attendance/me/today
POST /api/attendance/me/check-in
POST /api/attendance/me/check-out
GET  /api/attendance
POST /api/attendance
PUT  /api/attendance/{attendance_id}
```

## Testing

I verified the project with backend tests, frontend tests, and a production
Angular build.

Current status:

- Backend: 63 tests passing
- Frontend: 91 tests passing
- Angular production build: successful

Run backend tests:

```powershell
backend\.venv\Scripts\python.exe -m pytest backend\tests -q
```

Run frontend tests:

```powershell
Set-Location frontend
npm test -- --watch=false
```

Create a production frontend build:

```powershell
npm run build
```

## Development Status

The main modules are implemented:

- Authentication and role authorization
- Protected dashboard
- Employee CRUD
- Department CRUD
- Employee profile
- Attendance check-in, check-out, and record management
- Leave requests, approval, rejection, and cancellation
- Overlapping leave-request validation
- Live dashboard aggregation
- Employee, attendance, and leave reports with CSV export
- Account profile and password management
- Docker deployment configuration
- Docker Compose stack for frontend, backend, and MySQL

The next planned work is:

- CI/CD automation

## Security

- Never commit `backend/.env`
- Use a strong JWT secret
- Replace development database credentials
- Restrict CORS origins to trusted domains
- Use HTTPS in production
- Rotate credentials immediately if they are exposed

## Author

**Ajmal Basha**

- GitHub: [@Ajmal-Basha](https://github.com/Ajmal-Basha)
- Project: [Employee Management System](https://github.com/Ajmal-Basha/employee-management-system)

## License

License information has not been specified for this repository.
