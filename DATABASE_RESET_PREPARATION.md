# Development Database Reset Preparation

## Runbook status

On 2026-12-24, this procedure was carried out after explicit approval for the
local development database `employee_management` and its backup destination.
The backup was verified and preserved outside the repository, the database
was recreated, migrations reached revision `0004`, and the WorkHive seed
completed its count and relationship checks.

This status does not authorize any future database reset.

## Approval gate

Before any reset, explicitly approve both:

1. The exact development database name shown by the local configuration.
2. The absolute path and filename for its SQL backup.

Do not continue if `ENVIRONMENT` is not `development`, if the configured
database name differs from the approved name, or if the backup cannot be
created and checked. Never run this procedure against production.
Stop the backend and any other applications writing to the database before
creating the backup. Choose a new backup filename that does not already exist.

## Procedure after approval

Run commands from the repository root in PowerShell. First confirm the
non-secret target settings:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -c "from app.core.config import get_settings; s=get_settings(); print(f'ENVIRONMENT={s.environment}; DB_NAME={s.db_name}; DB_HOST={s.db_host}; DB_PORT={s.db_port}')"
Set-Location ..
```

Compare the printed environment and database name to the explicit approval.
Then create a backup using the approved name and path. `--password` prompts
for the database account password rather than placing it in the command:

```powershell
mysqldump --host=APPROVED_HOST --port=APPROVED_PORT --user=AUTHORIZED_USER --password --single-transaction --routines --triggers --databases APPROVED_DATABASE_NAME --result-file="C:\REPLACE_WITH_APPROVED_PATH\workhive-backup.sql"
```

Check that the exact backup file exists, is non-empty, and record its hash
before proceeding:

```powershell
Get-Item "C:\REPLACE_WITH_APPROVED_PATH\workhive-backup.sql" | Select-Object FullName, Length
Get-FileHash "C:\REPLACE_WITH_APPROVED_PATH\workhive-backup.sql" -Algorithm SHA256
```

Only after verifying the backup and reconfirming the exact target, connect to
MySQL with an account authorized to recreate that database:

```powershell
mysql --host=APPROVED_HOST --port=APPROVED_PORT --user=AUTHORIZED_USER --password
```

At the MySQL prompt, replace the placeholder with the approved database name
and execute the following. Do not paste these statements until the target and
backup have been verified:

```sql
DROP DATABASE `<APPROVED_DATABASE_NAME>`;
CREATE DATABASE `<APPROVED_DATABASE_NAME>`
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
EXIT;
```

Apply the preserved Alembic migrations and run the development seeder:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m app.seed
Set-Location ..
```

The seed command performs its own count and relationship checks and prints the
verified totals. Expected fresh-database minimums are 2 Admins, 4 HR users,
25 Employee users and linked profiles, 6 departments, 300 attendance records,
and 40 leave requests. Confirm the command reports success before opening the
application. If migration, seeding, or verification fails, stop and restore
only from the verified backup after confirming the restore target.

**Any future reset requires separate explicit approval of its exact target
and backup destination.**
