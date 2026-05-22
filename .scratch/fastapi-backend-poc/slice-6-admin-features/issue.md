# Slice 6: Admin Features

## Parent

# FastAPI Backend API PoC - See `.scratch/fastapi-backend-poc/issue.md`

## What to build

Admin-only endpoints to view all Teams and Users in the system:

1. **List All Teams Endpoint**: `GET /admin/teams` - returns all Teams in the system
2. **List All Users Endpoint**: `GET /admin/users` - returns all Users across all Teams
3. **Admin Authorization**: Only Admin users can access these endpoints
4. **Task Access**: Admins can access Tasks from any Team

## Acceptance criteria

- [ ] GET /admin/teams returns all Teams in the system
- [ ] GET /admin/users returns all Users across all Teams
- [ ] Admins can access Tasks from any Team
- [ ] Regular Users cannot access admin endpoints (403 Forbidden)

## Blocked by

- Slice 2: Team Management (needs Team and User models)