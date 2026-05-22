# Slice 3: Task CRUD - Read

## Parent

# FastAPI Backend API PoC - See `.scratch/fastapi-backend-poc/issue.md`

## What to build

Task model with Team scoping and endpoints to list Tasks:

1. **Task Model**: Title, description, team_id foreign key, created_by foreign key, created_at, updated_at timestamps
2. **List Tasks Endpoint**: `GET /tasks` - returns all Tasks in the current User's Team
3. **Task Schema**: Request/Response model for Task with proper validation

## Acceptance criteria

- [ ] Task model created with title, description, team_id, created_by, timestamps
- [ ] GET /tasks returns Tasks only from the current User's Team
- [ ] User cannot access Tasks from other Teams
- [ ] Task schema validates required fields (title, description)

## Blocked by

- Slice 2: Team Management (needs Team model for foreign key)