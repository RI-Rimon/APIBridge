# APIBridge

**APIBridge** is a full-stack API mocking, documentation, team collaboration, and breaking-change detection board built with Django, Django REST Framework, and a dark-themed single-page dashboard.

## Features

- **Project Workspaces**: Organize endpoints by project slug with owner-scoped session authentication.
- **Instant Mock Endpoints**: Public `/mock/<project_slug>/<endpoint_path>` routes serve configurable JSON responses with one-click copyable mock URLs.
- **Endpoint Lifecycle Tracking**: Track each route across `planned`, `building`, and `ready` statuses with live search (`?search=`) and status filtering (`?status=`).
- **Breaking-Change Detection**: Automatically compares updated `sample_response` JSON payloads against the previous schema and surfaces a red/amber warning banner whenever top-level keys are removed.
- **Collaboration Notes**: Per-endpoint discussion thread powered by `/api/notes/`.
- **Zero-CORS Same-Origin Dashboard**: Served directly at `http://127.0.0.1:8000/` with Django session authentication and CSRF protection.

## Tech Stack

- **Backend**: Python, Django 6, Django REST Framework, SQLite
- **Frontend**: Vanilla HTML5, CSS3 (Plus Jakarta Sans, JetBrains Mono, dark theme with `#a3e635` / `#505957` accents), ES6 `fetch()`

## Folder Structure

```text
.
├── .venv/                  # Python virtual environment
├── backend/
│   ├── config/             # Django project settings & root URL routing
│   ├── endpoints/          # Models, serializers, views, URLs, and tests
│   ├── db.sqlite3          # SQLite database
│   └── manage.py           # Django management CLI
├── frontend/
│   ├── index.html          # Single-page APIBridge dashboard
│   ├── styles.css          # Dark theme & responsive layout styles
│   └── app.js              # DRF session-authenticated API client & UI logic
└── README.md
```

## Local Setup

1. **Activate the virtual environment** (from the project root):

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

2. **Apply migrations (if needed) and create a user**:

   ```powershell
   cd backend
   python manage.py migrate
   python manage.py createsuperuser
   ```

3. **Run the development server**:

   ```powershell
   cd backend
   python manage.py runserver
   ```

   Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser and sign in via `/api-auth/login/?next=/`.

4. **Run the test suite**:

   ```powershell
   cd backend
   python manage.py test
   ```

## Load Demo Data

Populate realistic showcase data (users, an **E-Commerce App** project, 3 endpoints including a breaking-change alert, and 2 collaboration notes) with the idempotent `seed_data` command:

```powershell
cd backend
python manage.py seed_data
```

**Demo Login Credentials:**

- **Owner (`demo_backend`)**: `demo_backend` / `demo1234`
- **Member (`demo_frontend`)**: `demo_frontend` / `demo1234`
