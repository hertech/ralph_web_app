# Slice 2: Team Management

## Parent

# FastAPI Backend API PoC - See `.scratch/fastapi-backend-poc/issue.md`

## What to build

Team model and Admin-only team management endpoints:

1. **Team Model**: Name field, created_at timestamp, foreign key relationship to Users
2. **Team CRUD Endpoints**:
   - `POST /teams` - Create Team (Admin only)
   - `GET /teams` - List Teams (Admin only)
   - `GET /teams/{id}/users` - List Users in Team (Admin only)
3. **Authorization**: Admin-only endpoints for team management
4. **User Model Update**: Add team_id foreign key relationship to Team model

## Acceptance criteria

- [ ] Team model created with name and created_at
- [ ] Admin can create a new Team via POST /teams
- [ ] Admin can list all Teams via GET /teams
- [ ] Admin can list Users in a Team via GET /teams/{id}/users
- [ ] Regular Users cannot access team management endpoints
- [ ] User model has team_id foreign key

## Blocked by

- Slice 1: Setup & Authentication (needs User model with is_admin flag)