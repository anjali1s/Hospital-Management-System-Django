# Hospital Management System

A web-based **Hospital Management System** developed using Django, Python, HTML, CSS, and JavaScript. The system helps manage hospital operations such as patient registration, doctor management, appointment booking, appointment approval, and role-based access.

## Overview

The Hospital Management System is designed to simplify basic hospital workflows by providing different functionalities for administrators, doctors, patients, receptionists, nurses, and accountants.

Patients can register and book appointments, while doctors can manage appointment requests. The system also includes consultation, prescription, billing, and payment-related workflows as part of its development.

## Features

- **User Authentication:** Secure login, logout, registration, and password management.
- **Role-Based Access:** Different access permissions for hospital staff and patients.
- **Patient Registration:** Patients can create their accounts.
- **Doctor Management:** Admin can manage doctor accounts and availability.
- **Appointment Booking:** Patients can book available appointment slots.
- **Appointment Approval:** Doctors can review and manage appointment requests.
- **Appointment Dashboard:** View and manage appointment information.
- **Double Booking Prevention:** Database constraints help prevent duplicate slot bookings.
- **Reception Management:** Receptionists can register walk-in patients and book appointments.
- **Nurse Management:** Support for recording patient vitals.
- **Prescription Management:** Consultation and prescription workflow.
- **Billing and Payments:** Invoice and payment management.
- **Receipt Management:** View and print receipts for recorded payments.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django | Web framework |
| HTML5 | Frontend structure |
| CSS3 | Styling and layout |
| JavaScript | Frontend interactions |
| SQLite | Database |
| Git & GitHub | Version control |

## Project Structure

```text
Hospital-Management-System-Django/
│
├── config/             # Django project configuration
├── hms/                # Main application
├── static/             # Static files
├── staticex/           # Additional static assets
├── templates/          # HTML templates
├── templatesex/        # Additional templates
├── manage.py           # Django management script
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/anjali1s/Hospital-Management-System-Django.git
```

### 2. Navigate to the Project Directory

```bash
cd Hospital-Management-System-Django
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

For Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Environment Variables

Use `.env.example` as a reference and configure the required environment variables in your local `.env` file.

### 7. Apply Database Migrations

```bash
python manage.py migrate
```

### 8. Create Superuser

```bash
python manage.py createsuperuser
```

### 9. Run the Development Server

```bash
python manage.py runserver
```

Open your browser and visit:

```text
http://127.0.0.1:8000/
```

Admin panel:

```text
http://127.0.0.1:8000/admin/
```

## Demo Accounts

For development and testing, demo accounts can be generated using:

```bash
python manage.py seed_demo --password "ChooseYourOwn123"
```

Available usernames:

- `demo_admin`
- `demo_patient`
- `demo_doctor`
- `demo_receptionist`
- `demo_nurse`
- `demo_accountant`

**Note:** Demo credentials are for local development only. Do not use these accounts in production.

## Testing

Run the Django test suite using:

```bash
python manage.py test
```

## Future Enhancements

- Complete patient medical history and document management.
- Doctor scheduling with breaks and leave management.
- Queue and token management.
- Laboratory and pharmacy modules.
- Emergency and admission management.
- Email and appointment notifications.
- Reports and analytics dashboard.
- Audit logs and database backups.
- Improved frontend interactions.

## Security and Limitations

- CSRF protection is enabled.
- Role-based access control is implemented.
- Idle session timeout is configured.
- This project is intended for educational and development purposes.
- Do not use real patient data or rely on this system for clinical decisions.
- Production deployment requires proper security configuration, HTTPS, a secure secret key, `DEBUG=False`, and static file hosting.

## Author

**Anjali Sharma**

GitHub: [@anjali1s](https://github.com/anjali1s)

## License

This project is developed for educational purposes.
