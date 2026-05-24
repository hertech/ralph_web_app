# Implementation Plan for Ralph Wiggum – Tracer Bullet (FastAPI PoC)

**Purpose**  
Create a concise, end‑to‑end tracer bullet that validates the core FastAPI backend architecture (auth, team isolation, task CRUD) as defined in `docs/prd/001-fastapi-backend-poc.md`. This plan is written for the `ralph.sh` automation agent so it can execute the work in discrete, scripted steps.

---

## Success Criteria
- [ ] A runnable FastAPI app (`python -m app.main`) exposing:
  - `/auth/login` (JWT token)
  - `/users/*` (admin‑only CRUD)
  - `/tasks/*` (team‑scoped CRUD)
  - `/docs` (OpenAPI spec)
- [ ] SQLite DB (`app.db`) with `User`, `Team`, `Task` tables created.
- [ ] `scripts/setup_admin.py` creates the first Admin and a default Team.
- [ ] Pytest suite passes for the implemented endpoints.

---

## Step‑by‑Step Breakdown

1. **Initialize Project Skeleton**  
   - Create `app/` package (`database.py`, `models.py`, `schemas.py`, `auth.py`, `endpoints/`, `main.py`).  
   - Add `requirements.txt` with FastAPI, SQLAlchemy, SQLite, bcrypt, PyJWT, pytest‑asyncio.

2. **Database Layer**  
   - Implement `app/database.py`: SQLite engine, session local, connection URL abstraction.  
   - Define models in `app/models.py` (`Team`, `User`, `Task`) with relationships.  
   - Add Pydantic schemas in `app/schemas.py`.

3. **Authentication**  
   - Build `app/auth.py`: password hashing (bcrypt), JWT creation/validation, security dependencies.  
   - Create `app/endpoints/auth.py`: `/auth/login` (token response) and `/auth/me` (protected user info).

4. **Admin Bootstrap Script**  
   - Write `scripts/setup_admin.py` to:  
     - Connect to DB, insert first Admin user (email, hashed password, `is_admin=True`).  
     - Create a default `Team` and associate the Admin.  
     - Print success message.

5. **User Management Endpoints**  
   - Implement `app/endpoints/users.py`:  
     - `POST /users` – Admin‑only, create new User.  
     - `GET /users` – Admin‑only, list all Users.  
     - `DELETE /users/{id}` – Admin‑only, delete a User.  
   - Add role‑based access checks (Admin ⇢ `is_admin`).

6. **Team Management Endpoints (Admin)**  
   - Implement `app/endpoints/teams.py`:  
     - `POST /teams` – Admin‑only, create Team.  
     - `GET /teams` – Admin‑only, list Teams.  
     - `GET /teams/{id}/users` – Admin‑only, list Team members.

7. **Task CRUD Endpoints**  
   - Implement `app/endpoints/tasks.py`:  
     - `POST /tasks` – Authenticated User, create Task for own Team.  
     - `GET /tasks` – Authenticated User, list Tasks in own Team.  
     - `GET /tasks/{id}` – Get Task details.  
     - `PUT /tasks/{id}` – Update Task.  
     - `DELETE /tasks/{id}` – Delete Task.  
   - Enforce team isolation (Task `team_id` must match User’s Team).

8. **Application Assembly**  
   - Wire all routers in `app/main.py`.  
   - Configure OpenAPI docs (`/docs`) and generic error handlers.  
   - Ensure entry point `python -m app.main` runs the server with `uvicorn`.

9. **Testing**  
   - Add pytest fixtures for DB session and TestClient.  
   - Write tests covering: login & token, admin CRUD, task CRUD respecting team boundaries.  
   - Verify `pytest -q` passes.

10. **Documentation & Run Scripts**  
    - Update `README.md` with install, run, bootstrap, and test instructions.  
    - Add a `Makefile` with `make install`, `make run`, `make test` shortcuts.

---

## Execution Flow for Ralph

1. **Run the script**: `./ralph.sh <iteration_number>` – each iteration will execute the next step above.  
2. **Progress tracking**: Append a short status line to `progress.txt` after each completed step (e.g., “✓ Database layer implemented”).  
3. **Auto‑commit**: After a step succeeds, `git add . && git commit -m "Step X: <description>"`.  
4. **Completion detection**: When a step appends `<promise>COMPLETE</promise>` to `progress.txt`, the script should exit automatically.

---

## Checklist (to be placed in `progress.txt`)

- [ ] Initialize project skeleton  
- [ ] Database layer (engine, models, schemas)  
- [ ] Authentication (bcrypt + JWT)  
- [ ] Admin bootstrap script  
- [ ] User management endpoints  
- [ ] Team management endpoints  
- [ ] Task CRUD endpoints  
- [ ] Application assembly (`app.main`)  
- [ ] Test suite implementation  
- [ ] Documentation & run scripts  

Each checkbox should be ticked (`[x]`) once the corresponding step is finished and committed.

---

**Note** – Keep changes minimal and focused; only modify the files explicitly mentioned in each step. Do **not** refactor unrelated code or introduce extra features beyond the tracer bullet scope.