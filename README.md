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
│   ├── main.py           # FastAPI application entry point
│   ├── endpoints/
│   │   ├── auth.py       # Authentication endpoints
│   │   ├── users.py      # User management (Admin only)
│   │   ├── teams.py      # Team management (Admin only)
│   │   └── tasks.py      # Task CRUD endpoints
│   └── scripts/
│       └── bootstrap.py  # Admin bootstrapping script
├── tests/                # Integration tests
├── scripts/              # Project scripts
├── docs/                 # Documentation (PRD, domain docs)
├── pyproject.toml        # Project configuration
└── Makefile              # Convenience commands
```

## Setup

### Prerequisites

- Python 3.10+
- `pip` (or `pipx`)

### Install

Create a virtual environment and install dependencies:

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies (including dev dependencies)
pip install -e ".[dev]"
```

### Configuration

Copy `.env.example` to `.env` and update values for your environment:

```bash
cp .env.example .env
```

Key configuration:

| Variable | Default | Description |
|------|-------|------|
| `DATABASE_URL` | `sqlite+aiosqlite:///./app.db` | Database connection string |
| `SECRET_KEY` | `change-me-in-production` | JWT signing secret (**change this!**) |
| `ALGORITHM` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | JWT token expiry time |

### Database

The application creates the SQLite database (`app.db`) automatically on first startup. To start fresh:

```bash
make clean
```

## Running the Application

### Development Server

```bash
uvicorn app.main:app --reload
```

Or using `Makefile`:

```bash
make run
```

The API will be available at `http://localhost:8000`.

### API Documentation

Interactive OpenAPI docs:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Usage

### 1. Bootstrap Admin User

Create the initial admin account and default team:

```bash
python -m app.scripts.bootstrap
```

Default credentials:

| Field | Value |
|-------|-------|
| Email | `admin@example.com` |
| Password | `admin password` |

### 2. Login

Request a JWT token:

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@example.com", "password": "admin password"}'
```

Response:

```json
{
  "access_token": "eyJ...",
  "token_type": "bearer"
}
```

### 3. API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `POST` | `/auth/login` | No | Login, receive JWT |
| `GET` | `/users` | Admin | List all users |
| `POST` | `/users` | Admin | Create user |
| `DELETE` | `/users/{user_id}` | Admin | Delete user |
| `GET` | `/teams` | Admin | List all teams |
| `POST` | `/teams` | Admin | Create team |
| `GET` | `/teams/{team_id}/users` | Admin | List team users |
| `GET` | `/tasks` | Authenticated | List tasks (team-scoped) |
| `POST` | `/tasks` | Authenticated | Create task |
| `GET` | `/tasks/{task_id}` | Authenticated | Get task |
| `PUT` | `/tasks/{task_id}` | Authenticated | Update task |
| `DELETE` | `/tasks/{task_id}` | Authenticated | Delete task |

### Authentication Header

All protected endpoints require a Bearer token:

```
Authorization: Bearer <your-jwt-token>
```

## Testing

### Run All Tests

```bash
make test
# or
pytest -v
```

### Run with Ruff Linting

```bash
make lint
# or
ruff check .
```

## Environment Variables

| Variable | Required | Default |
|------|--------|------|
| `SECRET_KEY` | Yes | `change-me-in-production` |
| `ALGORITHM` | No | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | `30` |
| `DATABASE_URL` | No | `sqlite+aiosqlite:///./app.db` |

## Makefile Targets

| Target | Description |
|--------|-------------|
| `install` | Install all dependencies |
| `run` | Start dev server |
| `test` | Run tests |
| `lint` | Run ruff linter |
| `clean` | Remove generated files |

## Architecture Notes

This PoC uses:

- **FastAPI** for the web framework (async, auto OpenAPI docs)
- **SQLAlchemy 2.0** with async engine for the ORM
- **SQLite** for the PoC database (PostgreSQL-ready via URL abstraction)
- **bcrypt** for password hashing
- **python-jose** for JWT tokens
- **Pydantic** for request/response validation