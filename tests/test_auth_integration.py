"""Integration tests for the full authentication flow."""

import asyncio
import contextlib
import uuid

import pytest


@contextlib.contextmanager
def _create_tables_sync():
    from app.database import Base
    from app.database import engine as async_engine

    async def _inner():
        async with async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(_inner())
        yield
    finally:

        async def _drop():
            async with async_engine.begin() as conn:
                await conn.run_sync(Base.metadata.drop_all)

        loop.run_until_complete(_drop())
        loop.close()


@pytest.fixture
def client():
    with _create_tables_sync():
        from fastapi.testclient import TestClient

        from app.main import app

        yield TestClient(app)


class TestAdminBootstrapAndLoginFlow:

    @pytest.mark.asyncio
    async def test_bootstrap_and_login_as_admin(self, client):
        import app.scripts.bootstrap as bootstrap_mod
        from app.scripts.bootstrap import bootstrap

        test_email = f"admin_{uuid.uuid4().hex[:8]}@test.com"
        test_password = "bootstrap_test_pass_123"
        original_password = bootstrap_mod.DEFAULT_PASSWORD
        bootstrap_mod.DEFAULT_PASSWORD = test_password

        try:
            await bootstrap(email=test_email, password=test_password)
        finally:
            bootstrap_mod.DEFAULT_PASSWORD = original_password

        response = client.post(
            "/auth/login",
            json={"email": test_email, "password": test_password},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert len(data["access_token"]) > 0

    @pytest.mark.asyncio
    async def test_login_with_wrong_password_fails(self, client):
        import app.scripts.bootstrap as bootstrap_mod
        from app.scripts.bootstrap import bootstrap

        test_email = f"admin_wrong_{uuid.uuid4().hex[:8]}@test.com"
        test_password = "correct_password_123"
        original_password = bootstrap_mod.DEFAULT_PASSWORD
        bootstrap_mod.DEFAULT_PASSWORD = test_password

        try:
            await bootstrap(email=test_email, password=test_password)
        finally:
            bootstrap_mod.DEFAULT_PASSWORD = original_password

        response = client.post(
            "/auth/login",
            json={"email": test_email, "password": "wrong_password_mismatch"},
        )
        assert response.status_code == 401

    def test_login_nonexistent_account_returns_401(self, client):
        response = client.post(
            "/auth/login",
            json={"email": "nobody@nowhere.com", "password": "doesntmatter"},
        )
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_bootstrap_creates_default_team_and_admin(self, client):
        import app.scripts.bootstrap as bootstrap_mod
        from app.scripts.bootstrap import bootstrap

        test_email = f"admin_boot_{uuid.uuid4().hex[:8]}@test.com"
        bootstrap_mod.DEFAULT_PASSWORD = "default_test_pass_123"
        try:
            result = await bootstrap(email=test_email, password="default_test_pass_123")
        finally:
            bootstrap_mod.DEFAULT_PASSWORD = "change-me-in-production"

        assert isinstance(result, dict)
        assert "admin" in result
        assert "team" in result
        assert result["team"]["name"] == "Default Team"
        assert result["admin"]["is_admin"] is True
        assert result["admin"]["email"] == test_email


class TestTokenAuthOnProtectedEndpoints:

    def test_admin_list_users_requires_auth(self, client):
        response = client.get("/users")
        assert response.status_code == 401

    def test_admin_create_user_requires_auth(self, client):
        response = client.post(
            "/users",
            json={"email": "newuser@example.com", "password": "secure_pass_123", "team_id": 1},
        )
        assert response.status_code == 401

    def test_admin_list_teams_requires_auth(self, client):
        response = client.get("/teams")
        assert response.status_code == 401

    def test_admin_create_team_requires_auth(self, client):
        response = client.post("/teams", json={"name": "New Team"})
        assert response.status_code == 401

    def test_list_tasks_requires_auth(self, client):
        response = client.get("/tasks")
        assert response.status_code == 401

    def test_create_task_requires_auth(self, client):
        response = client.post("/tasks", json={"title": "Test Task"})
        assert response.status_code == 401

    def test_delete_user_requires_auth(self, client):
        response = client.delete("/users/1")
        assert response.status_code == 401

    def test_invalid_token_returns_401(self, client):
        response = client.get(
            "/users",
            headers={"Authorization": "Bearer invalid_token_string_abc123"},
        )
        assert response.status_code == 401


class TestExtendedAuthFlow:

    @pytest.mark.asyncio
    async def test_full_admin_workflow_create_team_and_user(self, client):
        """End-to-end: bootstrap -> login as admin -> create team -> create user -> verify both."""
        import app.scripts.bootstrap as bootstrap_mod
        from app.scripts.bootstrap import bootstrap

        admin_email = f"admin_wflow_{uuid.uuid4().hex[:8]}@test.com"
        admin_pw = "admin_workflow_pass_123"
        orig_pw = bootstrap_mod.DEFAULT_PASSWORD
        bootstrap_mod.DEFAULT_PASSWORD = admin_pw
        try:
            await bootstrap(email=admin_email, password=admin_pw)
        finally:
            bootstrap_mod.DEFAULT_PASSWORD = orig_pw

        login_resp = client.post(
            "/auth/login",
            json={"email": admin_email, "password": admin_pw},
        )
        assert login_resp.status_code == 200
        token = login_resp.json()["access_token"]

        team_name = f"Workflow Team {uuid.uuid4().hex[:6]}"
        team_resp = client.post(
            "/teams",
            json={"name": team_name},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert team_resp.status_code == 201
        team_data = team_resp.json()
        assert team_data["name"] == team_name
        team_id = team_data["id"]

        user_email = f"user_wflow_{uuid.uuid4().hex[:8]}@test.com"
        user_pw = "user_workflow_pass_123"
        user_resp = client.post(
            "/users",
            json={"email": user_email, "password": user_pw, "team_id": team_id},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert user_resp.status_code == 201
        user_data = user_resp.json()
        assert user_data["email"] == user_email
        assert user_data["team_id"] == team_id
        assert user_data["is_admin"] is False

        list_resp = client.get("/users", headers={"Authorization": f"Bearer {token}"})
        assert list_resp.status_code == 200
        emails = [u["email"] for u in list_resp.json()]
        assert user_email in emails

        teams_resp = client.get("/teams", headers={"Authorization": f"Bearer {token}"})
        assert teams_resp.status_code == 200
        team_names = [t["name"] for t in teams_resp.json()]
        assert team_name in team_names

    @pytest.mark.asyncio
    async def test_regular_user_login_and_task_access(self, client):
        """Admin creates user -> user logins -> accesses user-only endpoints."""
        import app.scripts.bootstrap as bootstrap_mod
        from app.scripts.bootstrap import bootstrap

        admin_email = f"admin_ruser_{uuid.uuid4().hex[:8]}@test.com"
        admin_pw = "ruser_admin_pass_123"
        orig_pw = bootstrap_mod.DEFAULT_PASSWORD
        bootstrap_mod.DEFAULT_PASSWORD = admin_pw
        try:
            await bootstrap(email=admin_email, password=admin_pw)
        finally:
            bootstrap_mod.DEFAULT_PASSWORD = orig_pw

        admin_login = client.post(
            "/auth/login",
            json={"email": admin_email, "password": admin_pw},
        )
        token = admin_login.json()["access_token"]

        new_team_name = f"RUser Team {uuid.uuid4().hex[:6]}"
        team_resp = client.post(
            "/teams",
            json={"name": new_team_name},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert team_resp.status_code == 201
        team_id = team_resp.json()["id"]

        user_email = f"ruser_{uuid.uuid4().hex[:8]}@test.com"
        user_pw = "ruser_pass_123"
        user_resp = client.post(
            "/users",
            json={"email": user_email, "password": user_pw, "team_id": team_id},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert user_resp.status_code == 201

        user_login = client.post(
            "/auth/login",
            json={"email": user_email, "password": user_pw},
        )
        assert user_login.status_code == 200
        user_token = user_login.json()["access_token"]

        task_resp = client.post(
            "/tasks",
            json={"title": "User Task", "description": "A task"},
            headers={"Authorization": f"Bearer {user_token}"},
        )
        assert task_resp.status_code == 201
        assert task_resp.json()["title"] == "User Task"
        assert task_resp.json()["team_id"] == team_id

        list_resp = client.get("/tasks", headers={"Authorization": f"Bearer {user_token}"})
        assert list_resp.status_code == 200
        assert len(list_resp.json()) >= 1

    @pytest.mark.asyncio
    async def test_non_admin_cannot_access_admin_endpoints(self, client):
        """Non-admin authenticated user must get 403, not 401."""
        import app.scripts.bootstrap as bootstrap_mod
        from app.scripts.bootstrap import bootstrap

        admin_email = f"admin_noadmin_{uuid.uuid4().hex[:8]}@test.com"
        admin_pw = "noadmin_admin_pass_123"
        orig_pw = bootstrap_mod.DEFAULT_PASSWORD
        bootstrap_mod.DEFAULT_PASSWORD = admin_pw
        try:
            await bootstrap(email=admin_email, password=admin_pw)
        finally:
            bootstrap_mod.DEFAULT_PASSWORD = orig_pw

        admin_login = client.post(
            "/auth/login",
            json={"email": admin_email, "password": admin_pw},
        )
        admin_token = admin_login.json()["access_token"]
        team_resp = client.post(
            "/teams",
            json={"name": "NoAdmin Team"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        team_id = team_resp.json()["id"]

        user_email = f"noadmin_{uuid.uuid4().hex[:8]}@test.com"
        user_resp = client.post(
            "/users",
            json={"email": user_email, "password": "noadmin_pass_123", "team_id": team_id},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert user_resp.status_code == 201

        user_login = client.post(
            "/auth/login",
            json={"email": user_email, "password": "noadmin_pass_123"},
        )
        user_token = user_login.json()["access_token"]

        post_users_resp = client.post(
            "/users",
            json={"email": "other@example.com", "password": "otherpass_123", "team_id": 1},
            headers={"Authorization": f"Bearer {user_token}"},
        )
        assert post_users_resp.status_code == 403

        get_users_resp = client.get("/users", headers={"Authorization": f"Bearer {user_token}"})
        assert get_users_resp.status_code == 403

        post_teams_resp = client.post(
            "/teams",
            json={"name": "Unauthorized Team"},
            headers={"Authorization": f"Bearer {user_token}"},
        )
        assert post_teams_resp.status_code == 403

    @pytest.mark.asyncio
    async def test_user_cannot_access_other_teams_tasks(self, client):
        """Users from different teams must not see each other's tasks."""
        import app.scripts.bootstrap as bootstrap_mod
        from app.scripts.bootstrap import bootstrap

        admin_email = f"admin_isolate_{uuid.uuid4().hex[:8]}@test.com"
        admin_pw = "isolate_admin_pass_123"
        orig_pw = bootstrap_mod.DEFAULT_PASSWORD
        bootstrap_mod.DEFAULT_PASSWORD = admin_pw
        try:
            await bootstrap(email=admin_email, password=admin_pw)
        finally:
            bootstrap_mod.DEFAULT_PASSWORD = orig_pw

        admin_login = client.post(
            "/auth/login",
            json={"email": admin_email, "password": admin_pw},
        )
        admin_token = admin_login.json()["access_token"]

        team1_name = f"Isolate Team 1 {uuid.uuid4().hex[:6]}"
        team2_name = f"Isolate Team 2 {uuid.uuid4().hex[:6]}"
        t1_resp = client.post(
            "/teams", json={"name": team1_name}, headers={"Authorization": f"Bearer {admin_token}"}
        )
        _ = t1_resp.json()["id"]

        t2_resp = client.post(
            "/teams", json={"name": team2_name}, headers={"Authorization": f"Bearer {admin_token}"}
        )
        team2_id = t2_resp.json()["id"]

        user2_email = f"user2_{uuid.uuid4().hex[:8]}@test.com"
        u2_resp = client.post(
            "/users",
            json={"email": user2_email, "password": "user2_pass_123", "team_id": team2_id},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert u2_resp.status_code == 201

        t1_task_resp = client.post(
            "/tasks",
            json={"title": "Team 1 Task", "description": "Secret task"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        t1_task_id = t1_task_resp.json()["id"]

        user2_login = client.post(
            "/auth/login",
            json={"email": user2_email, "password": "user2_pass_123"},
        )
        user2_token = user2_login.json()["access_token"]

        list_resp = client.get("/tasks", headers={"Authorization": f"Bearer {user2_token}"})
        assert list_resp.status_code == 200
        assert all(t["id"] != t1_task_id for t in list_resp.json())

        fetch_resp = client.get(
            f"/tasks/{t1_task_id}", headers={"Authorization": f"Bearer {user2_token}"}
        )
        assert fetch_resp.status_code == 403

    @pytest.mark.asyncio
    async def test_duplicate_email_rejected(self, client):
        """Creating a user with a duplicate email should return 409."""
        import app.scripts.bootstrap as bootstrap_mod
        from app.scripts.bootstrap import bootstrap

        admin_email = f"admin_dupl_{uuid.uuid4().hex[:8]}@test.com"
        admin_pw = "dupl_admin_pass_123"
        orig_pw = bootstrap_mod.DEFAULT_PASSWORD
        bootstrap_mod.DEFAULT_PASSWORD = admin_pw
        try:
            await bootstrap(email=admin_email, password=admin_pw)
        finally:
            bootstrap_mod.DEFAULT_PASSWORD = orig_pw

        admin_login = client.post(
            "/auth/login",
            json={"email": admin_email, "password": admin_pw},
        )
        admin_token = admin_login.json()["access_token"]

        team_resp = client.post(
            "/teams", json={"name": "Dupl Team"}, headers={"Authorization": f"Bearer {admin_token}"}
        )
        team_id = team_resp.json()["id"]

        dupl_email = f"dupl_{uuid.uuid4().hex[:8]}@test.com"

        r1 = client.post(
            "/users",
            json={"email": dupl_email, "password": "pass1_123", "team_id": team_id},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert r1.status_code == 201

        r2 = client.post(
            "/users",
            json={"email": dupl_email, "password": "pass2_123", "team_id": team_id},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert r2.status_code == 409

    @pytest.mark.asyncio
    async def test_token_works_on_multiple_endpoints(self, client):
        """A single JWT token should authenticate across all endpoints."""
        import app.scripts.bootstrap as bootstrap_mod
        from app.scripts.bootstrap import bootstrap

        admin_email = f"admin_multi_{uuid.uuid4().hex[:8]}@test.com"
        admin_pw = "multi_admin_pass_123"
        orig_pw = bootstrap_mod.DEFAULT_PASSWORD
        bootstrap_mod.DEFAULT_PASSWORD = admin_pw
        try:
            await bootstrap(email=admin_email, password=admin_pw)
        finally:
            bootstrap_mod.DEFAULT_PASSWORD = orig_pw

        login_resp = client.post(
            "/auth/login",
            json={"email": admin_email, "password": admin_pw},
        )
        assert login_resp.status_code == 200
        token = login_resp.json()["access_token"]

        assert client.get("/users", headers={"Authorization": f"Bearer {token}"}).status_code == 200
        assert client.get("/teams", headers={"Authorization": f"Bearer {token}"}).status_code == 200

        team_resp = client.post(
            "/teams", json={"name": "Multi Team"}, headers={"Authorization": f"Bearer {token}"}
        )
        assert team_resp.status_code == 201

        user_email = f"multi_{uuid.uuid4().hex[:8]}@test.com"
        user_resp = client.post(
            "/users",
            json={"email": user_email, "password": "multi_pass_123", "team_id": team_resp.json()["id"]},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert user_resp.status_code == 201

    @pytest.mark.asyncio
    async def test_login_response_contains_correct_fields(self, client):
        """Login response should match TokenResponse schema exactly."""
        import app.scripts.bootstrap as bootstrap_mod
        from app.scripts.bootstrap import bootstrap

        admin_email = f"admin_resp_{uuid.uuid4().hex[:8]}@test.com"
        admin_pw = "resp_admin_pass_123"
        orig_pw = bootstrap_mod.DEFAULT_PASSWORD
        bootstrap_mod.DEFAULT_PASSWORD = admin_pw
        try:
            await bootstrap(email=admin_email, password=admin_pw)
        finally:
            bootstrap_mod.DEFAULT_PASSWORD = orig_pw

        login_resp = client.post(
            "/auth/login",
            json={"email": admin_email, "password": admin_pw},
        )
        assert login_resp.status_code == 200
        data = login_resp.json()

        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"
        assert isinstance(data["access_token"], str)
        assert len(data["access_token"]) > 0

    @pytest.mark.asyncio
    async def test_bootstrap_creates_default_team_named_correctly(self, client):
        """Bootstrap must create a team called 'Default Team'."""
        import app.scripts.bootstrap as bootstrap_mod
        from app.scripts.bootstrap import bootstrap

        admin_email = f"admin_tname_{uuid.uuid4().hex[:8]}@test.com"
        orig_pw = bootstrap_mod.DEFAULT_PASSWORD
        bootstrap_mod.DEFAULT_PASSWORD = "tname_admin_pass_123"
        try:
            await bootstrap(email=admin_email, password="tname_admin_pass_123")
        finally:
            bootstrap_mod.DEFAULT_PASSWORD = orig_pw

        login_resp = client.post(
            "/auth/login",
            json={"email": admin_email, "password": "tname_admin_pass_123"},
        )
        admin_token = login_resp.json()["access_token"]

        teams = client.get("/teams", headers={"Authorization": f"Bearer {admin_token}"})
        assert teams.status_code == 200
        team_names = [t["name"] for t in teams.json()]
        assert "Default Team" in team_names

    @pytest.mark.asyncio
    async def test_admin_can_delete_user(self, client):
        """Admin should be able to create and then delete a user."""
        import app.scripts.bootstrap as bootstrap_mod
        from app.scripts.bootstrap import bootstrap

        admin_email = f"admin_duser_{uuid.uuid4().hex[:8]}@test.com"
        admin_pw = "duser_admin_pass_123"
        orig_pw = bootstrap_mod.DEFAULT_PASSWORD
        bootstrap_mod.DEFAULT_PASSWORD = admin_pw
        try:
            await bootstrap(email=admin_email, password=admin_pw)
        finally:
            bootstrap_mod.DEFAULT_PASSWORD = orig_pw

        admin_login = client.post(
            "/auth/login",
            json={"email": admin_email, "password": admin_pw},
        )
        admin_token = admin_login.json()["access_token"]

        del_email = f"del_{uuid.uuid4().hex[:8]}@test.com"
        u_resp = client.post(
            "/users",
            json={"email": del_email, "password": "del_pass_123", "team_id": 1},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert u_resp.status_code == 201
        user_id = u_resp.json()["id"]

        del_resp = client.delete(f"/users/{user_id}", headers={"Authorization": f"Bearer {admin_token}"})
        assert del_resp.status_code == 204

        list_resp = client.get("/users", headers={"Authorization": f"Bearer {admin_token}"})
        emails = [u["email"] for u in list_resp.json()]
        assert del_email not in emails
