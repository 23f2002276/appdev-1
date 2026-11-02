# Examination Management Portal

A local Flask, Jinja2, Bootstrap, and SQLite application for administrators, examiners, and students. All workflows use server-rendered forms; no JavaScript is required. Bootstrap CSS is included locally.

## Run

Requires Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app app run
```

Open http://127.0.0.1:5000. On Windows, activate with `.venv\Scripts\activate`.

The app creates `instance/emp.sqlite`, its tables, and an administrator automatically. Sign in with `admin@emp.local` / `Admin@12345`. Set `ADMIN_EMAIL` and `ADMIN_PASSWORD` before the first run to choose other credentials. Change passwords under **My profile**.

## Try the workflows

```bash
flask --app app seed-demo
```

| Role | Email | Password |
| --- | --- | --- |
| Examiner | examiner@emp.local | Examiner@12345 |
| Student | student@emp.local | Student@12345 |

The optional seed adds a booking-ready exam, an exam open for slot creation, a published result, and a past booking ready for evaluation. Running it again preserves existing data. New examiners need admin approval.

Admin creates a course and examination, assigns approved examiners, sets timelines, and adds rubric weights totalling 100%. Open **Slot creation**, let examiners create slots, then open **Booking open** during its configured period. Slots start after booking closes and match the exam duration. Examiners evaluate their booked students once a slot starts; admin publishes results.

Capacity and duplicate-booking checks run inside SQLite write transactions. Schedule conflicts are rejected. Admin can reschedule bookings and reassign examiners with a reason. Removal archives records, preserving booking and evaluation history. Submitted evaluations are final and lock the rubrics.

Times use `Asia/Kolkata`; set `EMP_TIMEZONE` before creating data to use another IANA timezone. The generated session key persists in `instance/secret.key`; `SECRET_KEY` can override it. `flask --app app init-db` safely creates missing tables without resetting data.

## Structure

Routes, services, and models each use the same `admin/`, `teacher/`, and `student/` folders. `teacher` handles the Examiner role.

```text
app.py        Application factory and entry point
config/       CLI commands, app settings, database access, errors, and utilities
routes/       HTTP handlers and page responses
services/     Business rules and role workflows
models/       SQLite queries and persistence
schemas/      Database DDL and form validation
web/          Authentication guards, CSRF, transactions, and template helpers
seeds/        Optional demo data
templates/    Jinja templates
static/       CSS and images
```

Shared account and booking helpers sit alongside the role folders. The app factory in `app.py` wires these packages together. Infrastructure files live under `config/`.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```
