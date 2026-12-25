# Database Seed Report

## Model Review

The existing SQLAlchemy models were inspected before seeding:

- `User` and `UserRole`
- `Employee`, its account and reporting-manager links, and employee enums
- `Department` and its employee-head relationship
- `Attendance` and its employee/date uniqueness constraint
- `LeaveRequest`, its employee and reviewer foreign keys, and leave enums

The seed implementation uses these models and existing Alembic migrations.
No database columns or migration files were renamed or changed.

## Development Dataset

On a fresh development database, the idempotent seed creates:

| Data | Count |
| --- | ---: |
| Admin users | 2 |
| HR users | 4 |
| Employee users and linked profiles | 25 |
| Departments with employee heads | 6 |
| Attendance records | 500 |
| Leave requests | 50 |

Attendance is generated for 20 recent weekdays per employee and covers
present, late, absent, and half-day statuses. Leave records cover pending,
approved, rejected, and cancelled statuses. Reviewed requests use HR users as
reviewers.

New development accounts receive a bcrypt password hash derived from
`DEV_SEED_PASSWORD`. Existing users keep their current passwords. Password
values are not stored in the repository; account patterns and setup are in
`backend/DEV_CREDENTIALS.example.md`, and local credential notes are ignored
by Git.

## Integrity and Transaction Behavior

`seed_development_data` verifies role counts, employee-profile links,
department heads, reporting managers, attendance totals, leave statuses, and
HR reviewers before its transaction commits. Re-running the seed does not
duplicate the managed accounts, attendance dates, or sample leave requests.
The existing initial-admin seed is also transactional and idempotent.

The SQLite seed tests verified the fresh-database counts above, password
hashes, linked profiles, valid manager/head/reviewer relationships,
idempotency, and rollback on a simulated failure.

## Verification Results

- Backend: 67 tests passed.
- Frontend: 93 tests passed across 37 test files.
- Angular production build: passed.
- Backend tests reported one upstream Starlette/httpx deprecation warning.
- Seed and relationship checks ran against isolated SQLite test databases.
- After explicit approval, the local development database was backed up,
  recreated, migrated through Alembic revision `0004`, seeded, and verified.
- The live MySQL seed check returned 2 Admins, 4 HR users, 25 Employee users
  and profiles, 6 departments, 500 attendance records, and 50 leave requests.
- A dedicated local app account with database-scoped read/write permissions
  replaced the temporary admin credentials in `backend/.env` and was
  connection-tested.
- The verified pre-reset backup remains outside the repository.

## Reset Preparation

`DATABASE_RESET_PREPARATION.md` documents the backup, target confirmation,
recreation, migration, seed, and verification procedure. The reset described
above was performed only after approval of the exact development database and
backup location. Any future reset requires separate explicit approval.
