# Slice 1: Setup & Authentication

## Parent

# FastAPI Backend API PoC - See `.scratch/fastapi-backend-poc/issue.md`

## What to build

End-to-end authentication foundation for the FastAPI PoC:

1. **Database Setup**: SQLite-based SQLAlchemy engine and session factory (PostgreSQL-compatible for future migration)
2. **User Model**: Email, hashed_password (bcrypt), is_admin flag, team_id foreign key
3. **Password Hashing**: One-way bcrypt hashing for passwords
4. **JWT Authentication**: Token generation with User ID and Team ID in payload
5. **Login Endpoint**: `/auth/login` - accepts email/password, returns JWT token
6. **Protected Endpoint**: `/auth/me` - returns current user info from JWT
7. **Setup Script**: `scripts/setup_admin.py` - creates first Admin user with initial Team

## Acceptance criteria

- [ ] Application starts with SQLite database
- [ ] User can register via setup script
- [ ] Login endpoint accepts email/password and returns JWT
- [ ] Protected endpoint validates JWT and returns user info
- [ ] Passwords are hashed using bcrypt
- [ ] JWT tokens include User ID and Team ID

## Blocked by

None - can start immediately