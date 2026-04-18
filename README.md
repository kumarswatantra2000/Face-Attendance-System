# Face Attendance System

A Django-based face attendance project with webcam capture, user registration, face login, attendance check-in/check-out, and a simple dashboard.

## Features

- Register users with username, email, password, and face capture
- Store face encoding for recognition
- Save captured face images under `media/faces/`
- Login with either password or face recognition
- Mark daily attendance with face verification
- Show recent attendance records on the dashboard
- Display the saved face image on the dashboard profile card
- Use `Asia/Kolkata` timezone for local time display

## Tech Stack

- Python
- Django
- Django REST Framework
- MySQL
- OpenCV
- NumPy
- Pillow
- HTML, CSS, JavaScript

## Project Structure

```text
Face-Attendance-System/
|-- ai_attendancee_system_projec/   # Django project settings
|-- ai_attendence_system_app/       # Main app: views, models, urls
|-- ai_module/                      # Face encoding and recognition helpers
|-- static/                         # CSS and JavaScript
|-- templates/                      # HTML templates
|-- manage.py
|-- requirements.txt
|-- setup_mysql.py
```

## Requirements

- Python 3.10+
- MySQL server running locally
- Camera/webcam access in the browser

## Installation

### 1. Clone the repository

```powershell
git clone <repo-url>
cd Face-Attendance-System
```

### 2. Create and activate a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\activate
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

## Database Setup

This project uses MySQL with Django's MySQL backend.

Current development settings in `ai_attendancee_system_projec/settings.py` use:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'ai_job_attendense_db',
        'USER': 'root',
        'PASSWORD': '12345',
        'HOST': 'localhost',
    }
}
```

Update these values if your local MySQL username/password is different.

### Create the database

```powershell
python setup_mysql.py
```

### Run migrations

```powershell
python manage.py migrate
```

## Run the Project

```powershell
python manage.py runserver
```

Then open:

```text
http://127.0.0.1:8000/
```

## Main Routes

- `/` - Home page
- `/register/` - Register with face capture
- `/login/` - Login with password or face
- `/dashboard/` - Dashboard and recent attendance
- `/attendance/` - Face-based check-in/check-out
- `/logout/` - Logout

## Media and Static Files

- Uploaded face images are saved in `media/faces/`
- Static files are served from `static/`
- In development, Django serves media files when `DEBUG = True`

## Notes

- The repository ignores `venv/`, `__pycache__/`, `media/`, and editor/cache files through `.gitignore`
- Older users without a saved `face_image` can get one automatically the next time they use face login or face attendance
- This is currently a development-style setup; for production, move secrets and database credentials out of `settings.py`

## Quick Start Summary

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python setup_mysql.py
python manage.py migrate
python manage.py runserver
```
