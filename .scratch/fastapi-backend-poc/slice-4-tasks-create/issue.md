# Slice 4: Task CRUD - Create

## Parent

# FastAPI Backend API PoC - See `.scratch/fastapi-backend-poc/issue.md`

## What to build

Create Task endpoint with Team scoping and user tracking:

1. **Create Task Endpoint**: `POST /tasks` - creates a new Task in the current User's Team
2. **Task Creation Logic**: Automatically set team_id from User's Team and created_by from JWT
3. **Request Schema**: TaskCreate with title and description fields

## Acceptance criteria

- [ ] POST /tasks creates a new Task
- [ ] Task is automatically assigned to User's Team
- [ ] Task created_by is set from the authenticated User
- [ ] User cannot create Task for another Team

## Blocked by

- Slice 3: Task CRUD - Read (needs Task model with Team scoping)