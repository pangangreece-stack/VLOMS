# VLOMS

VLOMS (Violation of Local Ordinances Monitoring System) is a Django web
application for recording and monitoring local ordinance violations, tickets,
and payments.

## Project objectives

- Keep violation, violator, vehicle, ordinance, and location records in one
  application.
- Support the handling of tickets from issuance through payment.
- Provide role-based views for administrators, officers, and staff.
- Provide dashboards and reports to help monitor records and collections.

## Main features and modules

- **Accounts:** user registration, login, account approval, and role-based
  access.
- **Ordinances:** ordinance records, penalty amounts, and active status.
- **Violators and vehicles:** records associated with violation tickets.
- **Locations:** locations where violations are recorded.
- **Violation tickets:** ticket issuance, details, status, and ticket numbers.
- **Payments:** payment recording, history, receipts, and ticket balances.
- **Dashboards and reports:** administrative and officer dashboards, plus
  ticket and payment summaries.
- **Django admin:** administrative access to registered application records.

## Technologies

- Python 3.13 (the version used by the current local virtual environment)
- Django 6.1.3
- SQLite for local development
- PostgreSQL for production
- Gunicorn as the production WSGI server
- WhiteNoise for Django static files in production
- Render for hosting

## Project structure

```text
VLOMS_DJANGO/
├── accounts/
│   ├── migrations/
│   ├── templates/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── vloms/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── .env.example
├── .gitignore
├── Procfile
├── README.md
├── manage.py
├── render.yaml
└── requirements.txt
```

The local `db.sqlite3` file is intentionally excluded from source control. It
may contain personal and operational data; do not commit or upload it.

## Run locally on Windows

Open PowerShell and change to the project folder:

```powershell
cd "C:\xampp new\htdocs\VLOMS_DJANGO"
```

### Create and activate a virtual environment

Python 3.13 is recommended to match the current project environment.

```powershell
py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell prevents activation, allow it for the current PowerShell process
only, then activate the environment:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Gunicorn is intended for Render's Linux environment. Use Django's development
server for local Windows development.

### Prepare the local database

Local development uses SQLite when `DATABASE_URL` is not set and `DEBUG` is
enabled. Apply any pending migrations:

```powershell
python manage.py migrate
```

For a new local database, create an administrator account:

```powershell
python manage.py createsuperuser
```

Running migrations does not delete the existing local database. Do not remove
or replace `db.sqlite3` as part of deployment preparation.

### Start the development server

```powershell
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in a browser.

The settings read configuration from the process environment. `.env.example`
is a reference template; it is not automatically loaded by Django. Local
defaults are for development only and must not be used as production
credentials.

## Production deployment overview

Deployment is not performed by this repository configuration alone. Before
creating a Render service:

1. Keep the GitHub repository private if it contains project code that should
   not be public. Never commit `.env`, secrets, credentials, or `db.sqlite3`.
2. Create a managed Render PostgreSQL database. Choose a production-appropriate
   plan and region; place the database and web service in the same region.
3. Use the database's **internal** connection URL as `DATABASE_URL` in the
   Render environment settings. Treat it as a credential.
4. Configure `SECRET_KEY` as a generated secret, set `DEBUG` to `false`, and
   set `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` for the actual Render
   hostname. Use hostnames without a scheme in `ALLOWED_HOSTS`; use full
   `https://` origins in `CSRF_TRUSTED_ORIGINS`.
5. Configure the Render service from `render.yaml`. The build installs
   `requirements.txt`, collects static files, and applies Django migrations.
   The start command runs `gunicorn vloms.wsgi:application`.
6. Create a production administrator account from the Render Shell with
   `python manage.py createsuperuser`.

The Blueprint expects an existing PostgreSQL connection URL and does not
include a database plan. Create the database separately and provide its URL
when configuring the service; this avoids placing credentials in this file or
silently selecting a database plan.

Applying migrations creates or updates the production schema; it does **not**
copy records from local SQLite. Any data transfer must be planned separately,
backed up, and performed securely. Never transfer the local database by
committing it to GitHub.

The current email configuration uses Django's console backend. Production
email delivery is not configured; choose and configure an email provider
separately if the application needs to send email.
