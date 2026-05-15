# Job Board Platform

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/Django_REST_Framework-ff1709?style=for-the-badge&logo=django&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![JWT](https://img.shields.io/badge/JWT-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white)
![dotenv](https://img.shields.io/badge/dotenv-ECD53F?style=for-the-badge&logo=dotenv&logoColor=black)
![Postman](https://img.shields.io/badge/Postman-FF6C37?style=for-the-badge&logo=postman&logoColor=white)
![License](https://img.shields.io/badge/Internship-CodeAlpha-blue?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen?style=for-the-badge)

A backend REST API for a Job Board Platform handling job listings, employers, candidates, resumes, and applications. Built with Django, Django REST Framework, and PostgreSQL.

---

## Tech Stack

- Python 3.12
- Django 4.2
- Django REST Framework
- PostgreSQL with psycopg2
- JWT for authentication (SimpleJWT)
- django-filter for advanced job search
- Pillow for image handling

---

## Project Structure

```
CodeAlpha_JobBoardPlatform/
├── job_board/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── jobs/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── filters.py
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── urls.py
│   └── views.py
├── media/
├── .env
├── .gitignore
├── requirements.txt
└── manage.py
```

---

## Getting Started

### Prerequisites

- Python 3.12 installed
- PostgreSQL running locally

### Installation

```bash
git clone https://github.com/shahidalibangash01/CodeAlpha_JobBoardPlatform
cd CodeAlpha_JobBoardPlatform
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file in the root directory:

```
SECRET_KEY=your-secret-key-here
DEBUG=True
DB_NAME=job_board_db
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
```

### Database Setup

Create the database in PostgreSQL:

```sql
CREATE DATABASE job_board_db;
```

### Run Migrations & Create Superuser

```bash
python manage.py makemigrations jobs
python manage.py migrate
python manage.py createsuperuser
```

### Run the Server

```bash
python manage.py runserver
```

Server runs on `http://127.0.0.1:8000`

Admin panel at `http://127.0.0.1:8000/admin/`

---

## API Reference

### Auth

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| POST | `/api/auth/register/` | Public | Register as employer or candidate |
| POST | `/api/auth/login/` | Public | Login and get JWT token |
| POST | `/api/auth/refresh/` | Public | Refresh JWT token |
| GET | `/api/auth/me/` | Auth | Get logged-in user info and role |

### Employers

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/api/employers/` | Public | List all companies |
| GET | `/api/employers/<id>/` | Public | Get employer detail |
| GET/PUT/PATCH | `/api/employers/profile/edit/` | Employer | Update own profile |

### Candidates

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/api/candidates/<id>/` | Public | Get candidate profile |
| GET/PUT/PATCH | `/api/candidates/profile/edit/` | Candidate | Update own profile |

### Resumes

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/api/resumes/` | Candidate | List own resumes |
| POST | `/api/resumes/` | Candidate | Upload a resume (PDF/DOC/DOCX, max 5MB) |
| GET/PUT/DELETE | `/api/resumes/<id>/` | Candidate | Manage a specific resume |
| PATCH | `/api/resumes/<id>/set-primary/` | Candidate | Set resume as primary |

### Jobs

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/api/jobs/` | Public | Search and filter all open jobs |
| GET | `/api/jobs/<id>/` | Public | Get job detail |
| POST | `/api/jobs/post/` | Employer | Post a new job |
| GET/PUT/DELETE | `/api/jobs/<id>/edit/` | Employer | Manage own job listing |
| GET | `/api/jobs/my-listings/` | Employer | List own posted jobs |

### Applications

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| POST | `/api/jobs/apply/` | Candidate | Apply for a job |
| GET | `/api/applications/mine/` | Candidate | Track own applications |
| DELETE | `/api/applications/<id>/` | Candidate | Withdraw an application |
| GET | `/api/jobs/<job_id>/applications/` | Employer | View applicants for a job |
| PATCH | `/api/applications/<id>/update-status/` | Employer | Update application status |

### Notifications

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/api/notifications/` | Employer | List all notifications |
| PATCH | `/api/notifications/<id>/read/` | Employer | Mark one notification as read |
| PATCH | `/api/notifications/read-all/` | Employer | Mark all notifications as read |

### Stats & Reporting

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/api/stats/admin/` | Admin | Platform-wide statistics |
| GET | `/api/stats/employer/` | Employer | Own jobs and applications stats |

---

## Job Search Filters

The `/api/jobs/` endpoint supports the following query parameters:

```
?title=developer
?location=karachi
?job_type=full_time | part_time | contract | internship | remote
?experience_level=entry | mid | senior | lead
?salary_min=50000&salary_max=150000
?skills=python,django
?company=codealpha
?search=backend developer
?ordering=-created_at
```

---

## Authentication

Protected routes require a Bearer token in the Authorization header:

```
Authorization: Bearer <your_token>
```

Get the token by logging in via `/api/auth/login/`.

Register with `"role": "employer"` or `"role": "candidate"` to get the appropriate access level.

---

## Application Status Flow

```
applied → reviewing → shortlisted → interview → offered
                                              → rejected
applied → withdrawn  (candidate withdraws)
```

---

## Key Features

- Role-based registration: one endpoint creates either employer or candidate profile
- Advanced job search with 9 filter parameters and full-text search
- Resume upload with file type validation (PDF, DOC, DOCX) and 5MB size limit
- One application per job per candidate enforced at database and API level
- Application withdrawal preserves history by setting status to withdrawn
- Auto-notification to employer on every new application
- Employer stats: total jobs, applicants, status breakdown, top performing listings
- Admin panel with full data management for all 6 models
- Platform-wide reporting API for admin users

---

## Business Logic

- Registering with `role: employer` auto-creates an Employer profile linked to the user
- Registering with `role: candidate` auto-creates a Candidate profile linked to the user
- Setting a resume as primary automatically removes primary status from all other resumes
- Applying to a closed or paused job returns a validation error
- Duplicate applications are blocked at both the serializer and database level
- Every new application automatically triggers a notification for the employer

---

## Author

Shahid Ali  
GitHub: [shahidalibangash01](https://github.com/shahidalibangash01)  
LinkedIn: [Shahid Ali](https://www.linkedin.com/in/shahid-ali-bangash/)

---

## License

This project was built as part of the CodeAlpha Backend Development Internship.
