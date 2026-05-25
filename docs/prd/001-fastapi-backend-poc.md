# PRD: FastAPI Backend API PoC

## Problem Statement

Build a proof-of-concept backend API to validate the architecture for a SaaS platform:
- JWT-based authentication
- Team-based data isolation
- Admin and User roles
- CRUD on Tasks

## Solution

Build a minimal FastAPI backend with:
1. **Auth**: JWT tokens, bcrypt password hashing, login/protected endpoints
2. **Users**: Admin and regular Users with different permissions
3. **Teams**: Users belong to Teams, shared Task visibility within Teams
4. **Tasks**: Full CRUD operations
5. **Persistence**: SQLite (PoC), PostgreSQL-ready (production)
6. **Admin Bootstrap**: Setup script for first Admin user

## User Stories

| Priority | As a... | I want to... | So that... |
|----------|---------|--------------|------------|
| 1 | Admin | Create Teams | Organize Users |
| 2 | Admin | Create/Delete Users | Manage access |
| 3 | Admin | List Users/Teams | Manage the system |
| 4 | User | Log in with email/password | Access my Team's Tasks |
| 5 | User | CRUD Tasks in my Team | Track work |
| 6 | User | See my Teams | Know which Team I belong to |
| 7 | Admin | Access all Teams' Tasks | Manage the system |
| 8 | Developer | Bootstrap Admin user | Start using the system |
| 9 | Developer | Run locally with SQLite | Develop without DB setup |

## Implementation Decisions

### Core Modules

| Module | Purpose |
|--------|---------|
| `app/database.py` | SQLite engine + session factory |
| `app/models.py` | SQLAlchemy models (Team, User, Task) |
| `app/schemas.py` | Pydantic request/response models |
| `app/auth.py` | bcrypt hashing, JWT token handling |
| `app/endpoints/auth.py` | `/auth/login`, `/auth/me` |
| `app/endpoints/users.py` | Admin: POST/GET/DELETE `/users` |
| `app/endpoints/teams.py` | Admin: POST/GET `/teams`, GET `/teams/{id}/users` |
| `app/endpoints/tasks.py` | Authenticated: POST/GET/PUT/DELETE `/tasks` |
| `app/main.py` | FastAPI app, router setup, OpenAPI docs |
| `scripts/setup_admin.py` | Create first Admin + default Team |

### Key Decisions

- **Password hashing**: bcrypt
- **JWT payload**: user_id, team_id, expiry
- **Authorization**: Users can only access their Team's data; Admins can access all
- **Database**: SQLite for PoC, PostgreSQL-ready via URL abstraction

## Out of Scope

- User registration (Admin-only)
- Email verification
- Password reset
- Session refresh tokens
- Rate limiting
- Unit tests (integration tests only)
- Frontend

## Tracer Bullet Tasks (Junior Developer)

Each task implements one major component. Next junior reads `progress.txt` and picks next task.

### Infrastructure
1. **Task 1**: Create `app/` package skeleton, `requirements.txt`, `pyproject.toml`
2. **Task 2**: Create `app/database.py` - SQLite engine + session factory
3. **Task 3**: Create `app/models.py` - Team, User, Task SQLAlchemy models
4. **Task 4**: Create `app/schemas.py` - Pydantic models
5. **Task 5**: Create `app/auth.py` - bcrypt hashing + JWT functions
6. **Task 6**: Create `scripts/setup_admin.py` - first Admin + default Team

### API Endpoints
7. **Task 7**: Create `app/endpoints/auth.py` - `/login` endpoint
8. **Task 8**: Create `app/endpoints/users.py` - POST/GET /users (Admin only)
9. **Task 9**: Create `app/endpoints/teams.py` - POST/GET /teams (Admin only)
10. **Task 10**: Create `app/endpoints/tasks.py` - POST/GET/PUT/DELETE /tasks (Authenticated)

### Assembly & Testing
11. **Task 11**: Wire all routers in `app/main.py`, configure OpenAPI docs
12. **Task 12**: Create `tests/conftest.py` - DB fixture, test client
13. **Task 13**: Write tests for `/auth/login` (success + failure)
14. **Task 14**: Write tests for task CRUD (authenticated, team isolation)
15. **Task 15**: Update README.md with setup and run instructions

## Success Criteria

- [ ] `python -m app.main` runs server
- [ ] `/auth/login` returns JWT token
- [ ] Admin can create/list Teams and Users
- [ ] Authenticated Users can CRUD Tasks in their Team
- [ ] SQLite database created at `app.db`
- [ ] `/docs` shows OpenAPI documentation