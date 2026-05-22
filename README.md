# FastAPI Backend API PoC

A proof-of-concept backend API for a SaaS platform, demonstrating:

- JWT-based authentication
- Team-based data isolation
- Admin and regular User roles
- CRUD operations on Tasks

## Project Structure

```
.
├── app/
│   ├── database.py       # Database connection and session
│   ├── models.py         # Database models (User, Team, Task)
│   ├── schemas.py        # Pydantic request/response models
│   ├── auth.py           # Authentication logic (bcrypt, JWT)
│   ├── main.py           # FastAPI application
│   └── endpoints/
│       ├── auth.py       # Authentication endpoints
│       ├── users.py      # User management (Admin only)
│       ├── teams.py      # Team management (Admin only)
│       └── tasks.py      # Task CRUD endpoints
├── scripts/
│   └── setup_admin.py    # Admin bootstrapping script
└── tests/                # Integration tests
```

## Setup

1. Install dependencies:
```bash
pip install -e .
```

2. Run the application:
```bash
uvicorn app.main:app --reload
```

3. Access the API documentation:
```
http://localhost:8000/docs
```

4. Setup admin user:
```bash
python scripts/setup_admin.py