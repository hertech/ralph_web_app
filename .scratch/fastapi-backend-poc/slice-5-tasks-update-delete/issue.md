# Slice 5: Task CRUD - Update/Delete

## Parent

# FastAPI Backend API PoC - See `.scratch/fastapi-backend-poc/issue.md`

## What to build

Update and delete Task endpoints with Team-based authorization:

1. **Update Task Endpoint**: `PUT /tasks/{id}` - updates a Task in the current User's Team
2. **Delete Task Endpoint**: `DELETE /tasks/{id}` - deletes a Task from the current User's Team
3. **Authorization**: Users can only update/delete Tasks in their own Team
4. **Request Schema**: TaskUpdate with optional title and description fields

## Acceptance criteria

- [ ] PUT /tasks/{id} updates an existing Task
- [ ] DELETE /tasks/{id} removes a Task
- [ ] Users can only update/delete Tasks in their own Team
- [ ] Returns 404 if Task doesn't exist or belongs to another Team

## Blocked by

- Slice 4: Task CRUD - Create (needs Task model with full CRUD support)