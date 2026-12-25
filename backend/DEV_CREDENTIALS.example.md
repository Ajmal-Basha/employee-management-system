# WorkHive Development Account Guide

These accounts are for local development only. They are created by
`python -m app.seed` when `ENVIRONMENT=development`.

All newly created development accounts use the password configured in
`DEV_SEED_PASSWORD` in the ignored `backend/.env` file. No actual password is
stored in this document. The seeder does not replace passwords for accounts
that already exist.

## Sample accounts

| Role | Email |
| --- | --- |
| Admin | The value of `SEED_ADMIN_EMAIL`; defaults to `admin@workhive.test` |
| Admin | `admin2@workhive.test` |
| HR | `hr01@workhive.test` through `hr04@workhive.test` |
| Employee | `employee001@workhive.test` through `employee025@workhive.test` |

Use a unique password of at least 12 characters for `DEV_SEED_PASSWORD`.
Never put that password in this example, README, source code, or a committed
file. If a local credential note is needed, use the ignored
`backend/DEV_CREDENTIALS.md` path.
