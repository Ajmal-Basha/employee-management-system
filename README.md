# Employee Management System

A full-stack employee management application built with Angular, FastAPI,
SQLAlchemy, and MySQL.

## Phase 1: Environment setup

The initial project structure is ready:

- `frontend/` - standalone Angular 22 application
- `backend/app/` - modular FastAPI application
- `backend/tests/` - backend test package
- `backend/.env.example` - environment-variable template
- `backend/requirements.txt` - pinned backend dependency ranges

### Required tools

- Node.js 24 or newer
- npm 11 or newer
- Angular CLI 22
- Python 3.11 or newer
- MySQL 8
- Git

### Create the backend virtual environment

Run from the project root in PowerShell:

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install --upgrade pip
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

### Start the backend

Run from the project root:

```powershell
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload
```

Open `http://127.0.0.1:8000/docs` for the API documentation and
`http://127.0.0.1:8000/health` for the health check.

### Run the backend test

Run from the project root:

```powershell
backend\.venv\Scripts\python.exe -m pytest backend\tests -q
```

### Start the frontend

Run from the project root:

```powershell
cd frontend
npm start
```

Open `http://localhost:4200`.

### Phase 1 verification checklist

- Angular CLI reports version 22.3.1.
- `npm start` opens the Angular welcome page.
- The FastAPI health endpoint returns `{"status":"ok"}`.
- The backend test passes.
- No secrets are committed; copy `backend\.env.example` to `backend\.env`
  only when the application needs local configuration.

## Phase 2: Angular layout and routing architecture

The Angular application now provides:

- A lazy-loaded login route at `/login`
- A responsive admin layout at the root route
- Feature routes for dashboard, employees, departments, attendance, leave,
  reports, profile, and settings
- A wildcard route for unknown URLs
- Bootstrap 5 and Bootstrap Icons
- A responsive sidebar, top navigation, and mobile menu
- Placeholder feature pages that identify the future implementation phase

### Run the frontend

Run from the project root:

```powershell
cd frontend
npm start
```

Open `http://localhost:4200`. The root URL redirects to `/dashboard`.

### Verify Phase 2

Run from the project root:

```powershell
cd frontend
npm run build
npm test -- --watch=false
```

The build should complete successfully and all Angular tests should pass.
The initial bundle may produce a budget warning because Bootstrap is included;
the build remains successful.

## Phase 3: UI architecture and reusable components

Phase 3 now provides reusable standalone components for the application:

- `PageHeader` — title, subtitle, and optional action
- `StatusBadge` — success, danger, warning, and neutral statuses
- `EmptyState` — reusable no-records display
- `LoadingIndicator` — full or compact loading state
- `AlertMessage` — success, error, warning, and information alerts
- `ConfirmationDialog` — confirm/cancel dialog with destructive styling
- `FormFieldError` — Reactive Form validation messages
- `DataTable` — typed columns, rows, empty state, row selection, and sorting
- `Pagination` — page range, navigation, and page-change output
- `SearchFilterToolbar` — search, filter, and clear actions

The Dashboard route currently includes a Phase 3 UI architecture preview that
connects these components using Angular signals and computed signals.

### Verify Phase 3

Run from the project root:

```powershell
cd frontend
npm run build
npm test -- --watch=false
```

The build should complete without warnings and all Angular tests should pass.
