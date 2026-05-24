# Tracer Bullet Plan for FastAPI Backend PoC

**Goal:** Deliver a minimal, end‑to‑end “tracer bullet” that validates the core architecture of the FastAPI backend PoC (authentication, team‑based isolation, and task CRUD). This bullet will be small enough to implement in a single sprint but will exercise all critical layers (models, schemas, auth, routers, and database).

## Success Criteria
- [ ] A runnable FastAPI app (`python -m app.main`) that serves:
  - JWT‑based login (`/auth/login`)
  - Protected user management endpoints (`/users/*`) accessible only by Admin
  - Team‑scoped task CRUD (`/tasks/*`)
  - OpenAPI documentation at `/docs`
- [ ] SQLite database (`app.db`) is created and contains the expected tables.
- [ ] Admin bootstrap script (`scripts/setup_admin.py`) successfully creates the first Admin user and a default Team.
- [ ] Basic pytest suite passes for the implemented endpoints.

## Implementation Steps (in order)

1. **Project Skeleton**
   - Create `app/` package structure (database, models, schemas, auth, endpoints, main).
   - Add `requirements.txt` entries for FastAPI, SQLAlchemy, SQLite, bcrypt, PyJWT, and pytest‑asyncio.

2. **Database Layer**
   - Implement `app/database.py`:
     - SQLite engine + session local.
     - Logic to switch to PostgreSQL later (connection URL abstraction).
   - Define core models in `app/models.py`:
     - `Team` (id, name, created_at)
     - `User` (id, email, hashed_password, is_admin, team_id)
     - `Task` (id, title, description, team_id, created_by, created_at, updated_at)
   - Add `app/schemas.py` Pydantic models for request/response objects.

3. **Authentication**
   - Implement `app/auth.py`:
     - Password hashing with bcrypt.
     - JWT token creation/validation (include user_id, team_id, expiry).
     - Security dependencies for FastAPI routes.
   - Add `app/endpoints/auth.py`:
     - `/auth/login` – returns JWT.
     - `/auth/me` – current user info (protected).

4. **Admin Bootstrapping**
   - Create `scripts/setup_admin.py`:
     - Connects to DB, creates first Admin user (email, password) and a default Team.
     - Prints success message.

5. **User Management Endpoints**
   - Implement `app/endpoints/users.py`:
     - `POST /users` – Admin‑only: create new User.
     - `GET /users` – Admin‑only: list all Users.
     - `DELETE /users/{id}` – Admin‑only: delete a User.
   - Apply role‑based access control (Admin check).

6. **Team Management Endpoints (Admin)**
   - Implement `app/endpoints/teams.py`:
     - `POST /teams` – Admin‑only: create a new Team.
     - `GET /teams` – Admin‑only: list all Teams.
     - `GET /teams/{id}/users` – Admin‑only: list Team Users.

7. **Task CRUD Endpoints**
   - Implement `app/endpoints/tasks.py`:
     - `POST /tasks` – Authenticated User: create a Task for own Team.
     - `GET /tasks` – Authenticated User: list Tasks in own Team.
     - `GET /tasks/{id}` – Authenticated User: get Task details.
     - `PUT /tasks/{id}` – Authenticated User: update Task.
     - `DELETE /tasks/{id}` – Authenticated User: delete Task.
   - Ensure that a User can only operate on Tasks belonging to their Team.

8. **Application Assembly**
   - Wire all routers in `app/main.py`.
   - Configure OpenAPI docs (`/docs`) and error handlers.
   - Ensure `uvicorn` entry‑point (`python -m app.main`) runs the server.

9. **Testing**
   - Write pytest fixtures for DB session and test client.
   - Add tests covering:
     - Successful login & token issuance.
     - Admin creation and protection of admin routes.
     - Task CRUD flow respecting team isolation.
   - Ensure all tests pass with `pytest -q`.

10. **Documentation & Run Scripts**
    - Update `README.md` with:
      - How to install dependencies.
      - How to run the server (`uvicorn app.main:app --reload`).
      - How to bootstrap the first Admin (`python scripts/setup_admin.py`).
      - How to run the test suite.
    - Add a `Makefile` with shortcuts: `make install`, `make run`, `make test`.

## Minimal Scope for First Tracer Bullet
- Implement authentication and admin user creation.
- Implement task CRUD for a single team.
- Skip user registration endpoint (Admin‑only user creation is already covered).
- Omit email verification, password reset, and rate limiting.

This plan yields a **tracer bullet** that can be built, tested, and demonstrated within one development cycle, providing early feedback on the chosen architecture before extending to the full feature set outlined in the PRD.