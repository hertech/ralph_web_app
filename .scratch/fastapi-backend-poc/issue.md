# Issue: FastAPI Backend API PoC

**Triage:** ready-for-agent

## Problem Statement

I need to build a proof-of-concept backend API to validate the architecture and technical approach for a SaaS platform. The PoC should demonstrate:

- A standard Python/FastAPI backend structure
- JWT-based authentication
- Team-based data isolation
- Admin and regular User roles
- CRUD operations on a domain resource (Tasks)

The goal is to validate that this architecture works before building the full production system.

## Solution

Build a minimal but complete FastAPI backend that demonstrates:

1. **Authentication**: JWT tokens with password hashing, login endpoint, protected endpoints
2. **User Management**: Regular Users and Admins with different permissions
3. **Team Organization**: Users belong to Teams, shared Task visibility within Teams
4. **Task CRUD**: Full CRUD operations on Tasks (the API Resource)
5. **Data Persistence**: SQLite for the PoC, PostgreSQL-ready for production
6. **Admin Bootstrapping**: Setup script to create the first Admin user

## User Stories

1. As an Admin, I want to create a new Team, so that I can organize Users under it
2. As an Admin, I want to create a new User account, so that they can access the system
3. As an Admin, I want to delete a User account, so that they can no longer access the system
4. As an Admin, I want to list all Users in a Team, so that I can manage them
5. As a User, I want to log in with my email and password, so that I can access my Team's Tasks
6. As a User, I want to see all Tasks in my Team, so that I can see what needs to be done
7. As a User, I want to create a new Task, so that I can track work that needs to be completed
8. As a User, I want to update an existing Task, so that I can mark progress or change details
9. As a User, I want to delete a Task, so that I can remove completed or irrelevant work
10. As a User, I want to see my Teams, so that I know which Team I belong to
11. As a User, I want my password to be secure, so that my account cannot be compromised
12. As a User, I want to see the API documentation, so that I can understand how to use the API
13. As an Admin, I want to see all Teams in the system, so that I can manage them
14. As an Admin, I want to see all Users in all Teams, so that I can manage the system
15. As a Developer, I want a setup script to create the first Admin, so that I can start using the system
16. As a Developer, I want to run the application locally with SQLite, so that I can develop without database setup
17. As a User, I want my JWT token to expire after a reasonable time, so that my account remains secure
18. As an Admin, I want to be able to access Tasks from any Team, so that I can manage the system

## Implementation Decisions

### Modules to Build/Modify

1. **`app/database.py`**: Database connection and session management
   - SQLite for PoC, PostgreSQL for production
   - SQLAlchemy engine and session factory

2. **`app/models.py`**: Database models
   - `User`: email, hashed_password, is_admin, team_id
   - `Team`: name, created_at
   - `Task`: title, description, team_id, created_by, created_at, updated_at

3. **`app/schemas.py`**: Request/Response models (Pydantic)
   - User schemas (create, read, update)
   - Team schemas
   - Task schemas (create, read, update, delete)

4. **`app/auth.py`**: Authentication logic
   - Password hashing using bcrypt
   - JWT token generation and validation
   - Dependency for protected endpoints

5. **`app/endpoints/users.py`**: User management endpoints
   - POST /users - Create User (Admin only)
   - GET /users - List Users (Admin only)
   - DELETE /users/{id} - Delete User (Admin only)

6. **`app/endpoints/teams.py`**: Team management endpoints
   - POST /teams - Create Team (Admin only)
   - GET /teams - List Teams (Admin only)
   - GET /teams/{id}/users - List Team Users (Admin only)

7. **`app/endpoints/tasks.py`**: Task CRUD endpoints
   - POST /tasks - Create Task
   - GET /tasks - List Team Tasks
   - GET /tasks/{id} - Get Task details
   - PUT /tasks/{id} - Update Task
   - DELETE /tasks/{id} - Delete Task

8. **`app/endpoints/auth.py`**: Authentication endpoints
   - POST /auth/register - User registration
   - POST /auth/login - User login, returns JWT
   - GET /auth/me - Get current user info

9. **`scripts/setup_admin.py`**: Admin bootstrapping script
   - Creates the first Admin user
   - Sets up initial Team

10. **`app/main.py`**: FastAPI application setup
    - API router with all endpoints
    - OpenAPI documentation configuration
    - Error handlers

### Technical Clarifications

- **Password hashing**: Use bcrypt for one-way password hashing
- **JWT tokens**: Include User ID and Team ID in payload
- **Authorization**: Check User's Team ID before accessing/creating Tasks
- **Admin access**: Admins can access all Teams' data
- **Database migrations**: Use Alembic for future PostgreSQL migrations

## Testing Decisions

### What Makes a Good Test

- Test external behavior (HTTP responses, database state) not implementation details
- Use pytest and pytest-asyncio for async endpoint testing
- Use factory patterns for test data
- Mock external dependencies (password hashing, JWT signing)

### Which Modules Will Be Tested

1. **`app/models.py`**: Model creation, relationships
2. **`app/auth.py`**: Password hashing, token generation/validation
3. **`app/endpoints/auth.py`**: Login/register flow
4. **`app/endpoints/tasks.py`**: CRUD operations with authorization
5. **`app/endpoints/users.py`**: Admin-only user management

### Prior Art

- Use FastAPI's TestClient for endpoint testing
- Use pytest fixtures for database session management
- Follow the pattern from the FastAPI documentation for async testing

## Out of Scope

- User registration endpoint (Users created by Admin only)
- Password reset flow
- Email verification
- Session refresh tokens
- Rate limiting
- Logging and monitoring
- Unit tests for database models (integration tests only)
- UI/UX for the frontend (React frontend is separate)

## Further Notes

- This is a PoC, so some shortcuts may be acceptable (e.g., simple file structure, minimal error handling)
- The code should be structured to allow easy migration to PostgreSQL later
- The Admin setup script should be documented for developers
- OpenAPI documentation will be available at `/docs` endpoint