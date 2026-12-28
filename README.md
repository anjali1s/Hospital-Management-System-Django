# Smart Healthcare & Patient Management System (Final submission build)
University project. Not for real patient data or clinical use.

## Setup (Windows CMD, Python 3.10+)
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver
Test with `python manage.py test`.

## Use
1. Log in at /admin/ as the superuser (the Hospital Admin).
2. Add staff users with a role. For each doctor, also add a Doctor record with hours.
3. Patients register at /register/. Receptionists can register walk-ins and book for them.

Forgot password: the admin verifies the person and resets it in /admin/ (no OTP).

## Built
Custom user with 8 roles, login/logout/password change, patient registration, slot booking with database
double-booking constraints, role-checked status changes, appointment dashboard, CSRF, 30-minute idle session, website.

## Not built yet
Full patient profile, medical history and uploads; rescheduling, breaks, leave, queue tokens; nursing notes,
consultation amendments, laboratory, pharmacy, refunds, discounts, taxes, admissions, emergency, notifications,
reports/charts, audit logs, backups, public pages, JavaScript interactions, separate per-module apps.

## Limitations
Doctors have one daily time range, every day. For local use with DEBUG on; deployment needs
DEBUG off, a secret key, HTTPS and a static file server.

## Phase 2
Nurse records vitals for checked-in patients. Doctor finalises the consultation and prescription (print to PDF from the browser). Reception or accountant creates the invoice and records payments.

Receptionists open Receipts to view and print a receipt for any recorded payment.

## Demo logins (development only)
    python manage.py seed_demo --password "ChooseYourOwn123"
Usernames: demo_admin, demo_patient, demo_doctor, demo_receptionist, demo_nurse, demo_accountant (lab and pharmacy roles have no tools yet).
