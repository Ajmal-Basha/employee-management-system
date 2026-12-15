# Employee Management System

A full-stack Employee Management System built with Angular, FastAPI,
SQLAlchemy, and MySQL.

> Current stage: Phase 7 is complete. Authentication, dashboard foundations,
> employee CRUD, department management, and employee profile are implemented.
> Attendance and leave management are the next development milestones.

## Project overview

The application is organized as two separate projects:

- `frontend/` — Angular 22 standalone frontend
- `backend/` — FastAPI REST API and SQLAlchemy database layer

The frontend runs on `http://localhost:4200`. The backend runs on
`http://127.0.0.1:8000`.

## Development progress

### Completed

- Phase 1: Environment and backend foundation
- Phase 2: Angular routing and responsive admin layout
- Phase 3: Reusable UI architecture and shared components
- Phase 4: JWT authentication, sessions, guards, and role authorization
- Phase 5: Dashboard APIs, summary cards, and chart UI
- Phase 6: Employee database, CRUD APIs, Angular list/form/details pages,
  validation, and integration tests
- Phase 7: Department CRUD, department employee view, safe deletion, and
  employee profile management

### Current milestone

The project has working authentication, dashboard, employee CRUD, department
management, and employee profile workflows. The next milestone is attendance
management.

### Upcoming

- Attendance management
- Leave management
- Reports and analytics
- Production deployment

## Current features

### Authentication

- JWT login
- bcrypt password hashing
- Authenticated current-user endpoint
- Stateless logout
- Bearer-token HTTP interceptor
- Session persistence in browser storage
- Authentication route guard
- Role-based route guard
- Admin, HR, and Employee roles
- Login return URL handling

### Dashboard

- Protected dashboard summary endpoint
- Employee, department, attendance, and leave summary values
- Attendance statistics endpoint
- Department distribution endpoint
- Responsive summary cards
- CSS-based attendance and department charts
- Loading, error, retry, and empty states

### Employee management

- Employee create, read, update, and delete APIs
- Search by employee ID, name, or email
- Department and status filtering
- Sortable employee columns
- Paginated employee list
- Reactive create/edit form
- Employee details page
- Delete confirmation
- Frontend and backend validation
- API error mapping
- Admin/HR authorization

### Department management

- Department create, read, update, and delete APIs
- Department search, status filter, sorting, and pagination
- Department head employee assignment
- Department employee count
- Department employee view
- Safe deletion when employees are assigned
- Reactive create/edit form
- Department details page
- Admin/HR authorization

### Employee profile

- Authenticated employee profile API
- Own-profile get/update workflow
- Permitted phone, birth date, address, and photo updates
- Profile loading and error states
- Profile success notifications

### Frontend architecture

- Standalone Angular components
- Lazy-loaded feature routes
- Responsive admin layout
- Reusable UI components
- Angular signals and computed signals
- Reactive Forms
- Typed HttpClient services
- Route guards and HTTP interceptors
- Bootstrap 5 and Bootstrap Icons

### Backend architecture

- Modular FastAPI application
- Pydantic request and response schemas
- SQLAlchemy ORM
- Alembic migrations
- Modular service layer
- JWT and password security utilities
- Role authorization dependency
- In-memory test database for endpoint tests

### Database foundation

The current schema includes:

- `users`
- `departments`
- `employees`

The employee model includes:

- Unique employee ID and email
- Department foreign key
- Optional user account link
- Reporting-manager self relationship
- Department-head relationship
- Gender and employment-type enums
- Active/inactive status
- Salary and phone-number constraints
- Created and updated timestamps

Employee CRUD is available through:

```text
GET    /api/employees
GET    /api/employees/{id}
POST   /api/employees
PUT    /api/employees/{id}
DELETE /api/employees/{id}
```

The authenticated employee profile endpoints are:

```text
GET /api/employees/me
PUT /api/employees/me
```

## Technology stack

### Frontend

- Angular 22
- TypeScript
- Angular Router
- Reactive Forms
- HttpClient
- RxJS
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
- passlib/bcrypt
- pytest
- HTTPX

### Database

- MySQL 8

## Project structure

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
│   │   │   ├── attendance/
│   │   │   ├── leaves/
│   │   │   ├── reports/
│   │   │   ├── profile/
│   │   │   └── settings/
│   │   └── shared/
│   │       ├── components/
│   │       └── utils/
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
│   │   ├── services/
│   │   └── main.py
│   ├── tests/
│   ├── .env.example
│   └── requirements.txt
├── .gitignore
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

## Backend setup

Run all commands from the project root.

### 1. Create the virtual environment

```powershell
python -m venv backend\.venv
```

### 2. Install backend dependencies

```powershell
backend\.venv\Scripts\python.exe -m pip install --upgrade pip
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

### 3. Create the MySQL database

Run in MySQL Workbench or the MySQL command-line client:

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

Replace `change-me` with a strong local password.

### 4. Configure environment variables

```powershell
Copy-Item backend\.env.example backend\.env
```

Update `backend\.env`:

- `DB_PASSWORD`
- `JWT_SECRET_KEY`
- `SEED_ADMIN_EMAIL`
- `SEED_ADMIN_PASSWORD`
- `SEED_ADMIN_FULL_NAME`

Use a long random value for `JWT_SECRET_KEY`. Never commit `backend\.env`.

### 5. Apply database migrations

Run from `backend\`:

```powershell
cd backend
.\.venv\Scripts\python.exe -m alembic upgrade head
```

Return to the project root:

```powershell
cd ..
```

### 6. Seed the initial administrator

Run from `backend\`:

```powershell
cd backend
.\.venv\Scripts\python.exe -m app.seed
```

The seed command is idempotent. It creates the configured administrator only
when the email does not already exist.

### 7. Start the backend

Run from the project root:

```powershell
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload
```

The backend is available at:

- API: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

## Frontend setup

Run from the project root:

```powershell
cd frontend
npm install
npm start
```

The Angular development server uses `proxy.conf.json` to forward `/api`
requests to FastAPI at `http://127.0.0.1:8000`.

Open:

```text
http://localhost:4200
```

After authentication, the root route redirects to `/dashboard`. Unauthenticated
users are redirected to `/login`.

## API endpoints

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

The dashboard endpoints require an authenticated Admin or HR role.

### Employees

```text
GET    /api/employees
GET    /api/employees/{id}
POST   /api/employees
PUT    /api/employees/{id}
DELETE /api/employees/{id}
```

Employee endpoints require an authenticated Admin or HR role.

The authenticated employee profile endpoints are available to any linked
employee account:

```text
GET /api/employees/me
PUT /api/employees/me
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

Department endpoints require an authenticated Admin or HR role.

## Testing

At the current verification point:

- Backend: 54 tests passing
- Frontend: 91 tests passing
- Angular production build: successful

### Backend tests

Run from the project root:

```powershell
backend\.venv\Scripts\python.exe -m pytest backend\tests -q
```

The backend tests cover:

- Database URL construction
- Database session cleanup
- User, department, and employee models
- Alembic offline SQL generation
- Password hashing
- JWT creation and validation
- Login and current-user endpoints
- Logout behavior
- Role authorization
- Dashboard endpoint authorization
- Initial administrator seed behavior
- Employee schema validation
- Employee repository and service CRUD
- Employee endpoint CRUD, pagination, validation, and authorization
- Live MySQL connection smoke test
- Department service and endpoint CRUD
- Department safe-deletion behavior
- Department employee-view endpoint
- Employee profile get/update endpoint

### Frontend build

Run from `frontend\`:

```powershell
npm run build
```

### Frontend tests

Run from `frontend\`:

```powershell
npm test -- --watch=false
```

## Development workflow

The repository uses:

- `main` as the primary branch
- Feature branches for new work
- Conventional commit messages
- Pull Requests for merging
- Squash and merge for a clean history
- Automatic deletion of merged head branches

Example:

```text
feature/employee-crud
feat: implement employee management
```

## Security notes

- Never commit `backend\.env`.
- Use a long random JWT secret in production.
- Replace development database and seed passwords.
- Use HTTPS in production.
- Restrict CORS origins to trusted frontend domains.
- Keep database credentials outside source control.
- Rotate secrets immediately if they are exposed.

## Current limitations

The following modules are not implemented yet:

- Attendance management
- Leave management
- Reports and analytics
- Production deployment

The dashboard currently uses real API contracts, but its summary counts and
chart datasets remain placeholder values until the dashboard aggregation
queries are connected to employee, department, attendance, and leave data.
Employee and department records can already be created and managed through
their completed CRUD workflows.

## Repository

GitHub:

```text
https://github.com/Ajmal-Basha/employee-management-system
```
