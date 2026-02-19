# HireProffo - Django Job Portal

HireProffo is a Django full-stack project with role-based access for candidates and recruiters.

## Features

- Candidate registration, login, logout
- Recruiter registration/login with restricted recruiter portal access
- Role-based navigation and page access control
- Job listing page and recruiter job posting
- Candidate job application flow
- Resume upload support (PDF)
- Candidate dashboard: `My Applications`
- Recruiter dashboard: `Applications Received`
- Application status updates (`Applied`, `Shortlisted`, `Interview`, `Rejected`, `Selected`)
- Recruiter/admin remarks visible to candidates
- Light/Dark theme toggle

## Tech Stack

- Python
- Django
- SQLite (default database)
- HTML + CSS (Django templates)

## Project Structure

- `core/` - Home and jobs pages
- `users/` - Authentication and user role handling
- `applications/` - Jobs, applications, recruiter workflows

## Setup (Local)

1. Clone the repository.
2. Create and activate a virtual environment.
3. Install dependencies:

```bash
pip install django
```

4. Run migrations:

```bash
python manage.py migrate
```

5. Start server:

```bash
python manage.py runserver
```

6. Open:

- Home: `http://127.0.0.1:8000/`
- Admin: `http://127.0.0.1:8000/admin/`

## Optional Admin Setup

Create superuser:

```bash
python manage.py createsuperuser
```

Then log in to `/admin/` to manage users, jobs, and applications.

## Current Database

This project currently uses **SQLite** (`db.sqlite3`).

## Notes

- Uploaded resumes are stored in `media/` during development.
- `media/` and `db.sqlite3` are excluded via `.gitignore`.

## Next Improvements

- Prevent duplicate applications per user/job
- Add automated tests
- Move to PostgreSQL for deployment
- Improve validation and error handling
