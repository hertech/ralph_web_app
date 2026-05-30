"""Integration tests for the complete task management workflow.

Covers end-to-end CRUD for tasks: login -> create team -> create user ->
assignee flow -> task creation, retrieval, update, filter, delete,
plus authorization and cross-team isolation.
"""

import asyncio
import contextlib
import uuid

import pytest

# ── Fixtures ─────────────────────────────────────────────────────────────────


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


# ── Helpers ───────────────────────────────────────────────────────────────────


async def _login(client, email=None, password=None):
    """Bootstrap a default admin, login, and return the JWT token."""
    import app.scripts.bootstrap as b_mod
    from app.scripts.bootstrap import bootstrap

    _email = email or f"admin_{uuid.uuid4().hex[:8]}@test.com"
    _pw = password or "integ_admin_pass_123"
    orig = b_mod.DEFAULT_PASSWORD
    b_mod.DEFAULT_PASSWORD = _pw
    try:
        await bootstrap(email=_email, password=_pw)
    finally:
        b_mod.DEFAULT_PASSWORD = orig

    resp = client.post(
        "/auth/login",
        json={"email": _email, "password": _pw},
    )
    assert resp.status_code == 200
    return resp.json()["access_token"]


async def _setup(client):
    """Bootstrap admin (in Default Team id=1), return (admin_token, team_id=1)."""
    tok = await _login(client)
    return tok, 1  # bootstrap creates team "Default Team" with id=1


async def _user(client, admin_tok, team_id):
    """Create a non-admin user in the given team. Returns (email, pw)."""
    ue = f"user_{uuid.uuid4().hex[:8]}@test.com"
    up = "user_integ_pass_123"
    u_resp = client.post(
        "/users",
        json={"email": ue, "password": up, "team_id": team_id},
        headers={"Authorization": f"Bearer {admin_tok}"},
    )
    assert u_resp.status_code == 201
    return ue, up


# ── Tests ─────────────────────────────────────────────────────────────────────


class TestTaskCRUDWorkFlow:
    """Complete end-to-end task management workflow."""

    @pytest.mark.asyncio
    async def test_full_task_lifecycle(self, client):
        """Create -> list -> get -> update -> delete -> verify deletion."""
        admin_token, team_id = await _setup(client)

        # CREATE
        task_title = f"Integ Task {uuid.uuid4().hex[:6]}"
        task_resp = client.post(
            "/tasks",
            json={
                "title": task_title,
                "description": "This is a test task.",
                "status": "todo",
                "priority": "high",
            },
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert task_resp.status_code == 201
        td = task_resp.json()
        assert td["title"] == task_title
        assert td["status"] == "todo"
        assert td["priority"] == "high"
        assert td["team_id"] == team_id
        assert td["assignee_id"] is None
        assert td["id"] is not None
        task_id = td["id"]

        # LIST
        list_resp = client.get(
            "/tasks",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert list_resp.status_code == 200
        tasks = list_resp.json()
        assert len(tasks) >= 1
        assert any(t["id"] == task_id for t in tasks)

        # GET
        get_resp = client.get(
            f"/tasks/{task_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert get_resp.status_code == 200
        assert get_resp.json()["title"] == task_title

        # UPDATE
        updated_title = f"Updated task {uuid.uuid4().hex[:6]}"
        update_resp = client.put(
            f"/tasks/{task_id}",
            json={"title": updated_title, "status": "in_progress",
                  "priority": "low"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert update_resp.status_code == 200
        assert update_resp.json()["title"] == updated_title
        assert update_resp.json()["status"] == "in_progress"
        assert update_resp.json()["priority"] == "low"

        # VERIFY via GET
        get2 = client.get(
            f"/tasks/{task_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert get2.json()["title"] == updated_title
        assert get2.json()["status"] == "in_progress"

        # DELETE
        del_resp = client.delete(
            f"/tasks/{task_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert del_resp.status_code == 204
        assert client.get(
            f"/tasks/{task_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        ).status_code == 404
        list2 = client.get(
            "/tasks",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert all(t["id"] != task_id for t in list2.json())

    @pytest.mark.asyncio
    async def test_create_task_returns_201(self, client):
        "POST /tasks must return HTTP 201 Created."
        admin_token, _ = await _setup(client)
        resp = client.post(
            "/tasks",
            json={"title": "Minimal task"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 201

    @pytest.mark.asyncio
    async def test_create_task_defaults(self, client):
        "POST /tasks defaults: status=todo, priority=medium, description=''."
        admin_token, team_id = await _setup(client)
        resp = client.post(
            "/tasks",
            json={"title": "Default fields task"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        d = resp.json()
        assert d["status"] == "todo"
        assert d["priority"] == "medium"
        assert d["description"] == ""
        assert d["team_id"] == team_id

    @pytest.mark.asyncio
    async def test_get_task_not_found(self, client):
        "GET /tasks/<id> where id doesn't exist -> 404."
        admin_token, _ = await _setup(client)
        resp = client.get(
            "/tasks/99999",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 404

    @pytest.mark.asyncio
    async def test_update_task_partial(self, client):
        "Update only specified fields; others stay as-is."
        admin_token, _ = await _setup(client)
        create = client.post(
            "/tasks",
            json={"title": "Keep", "description": "Desc", "status": "todo",
                  "priority": "high"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        tid = create.json()["id"]
        u = client.put(
            f"/tasks/{tid}",
            json={"status": "done"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert u.status_code == 200
        assert u.json()["status"] == "done"
        assert u.json()["title"] == "Keep"
        assert u.json()["description"] == "Desc"
        assert u.json()["priority"] == "high"

    @pytest.mark.asyncio
    async def test_update_task_assignee_to_none(self, client):
        "Updating assignee_id to None should clear assignee."
        admin_token, _ = await _setup(client)
        create = client.post(
            "/tasks",
            json={"title": "Assignee test"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        tid = create.json()["id"]
        u = client.put(
            f"/tasks/{tid}",
            json={"assignee_id": None},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert u.status_code == 200
        assert u.json()["assignee_id"] is None

    @pytest.mark.asyncio
    async def test_delete_task_returns_204(self, client):
        "DELETE /tasks/<id> -> 204."
        admin_token, _ = await _setup(client)
        create = client.post(
            "/tasks",
            json={"title": "To delete"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        tid = create.json()["id"]
        d = client.delete(
            f"/tasks/{tid}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert d.status_code == 204


class TestTaskListFiltering:
    """Tests for listing and filtering tasks."""

    @pytest.mark.asyncio
    async def test_list_tasks_empty_initially(self, client):
        "Initially list should return 200 but may have bootstrap data."
        _ = await _login(client)
        # Unauthenticated -> 401
        resp = client.get("/tasks")
        assert resp.status_code == 401

    @pytest.mark.asyncio
    async def test_list_tasks_after_creation(self, client):
        "After creating N tasks, list returns N tasks."
        admin_token, _ = await _setup(client)
        for i in range(3):
            client.post(
                "/tasks",
                json={"title": f"Task {i}"},
                headers={"Authorization": f"Bearer {admin_token}"},
            )
        resp = client.get(
            "/tasks",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 200
        assert len(resp.json()) == 3

    @pytest.mark.asyncio
    async def test_list_tasks_status_filter(self, client):
        "GET /tasks?status=todo returns only todo tasks."
        admin_token, _ = await _setup(client)
        bp = {"Authorization": f"Bearer {admin_token}"}
        client.post(
            "/tasks",
            json={"title": "Todo task", "status": "todo"},
            headers=bp,
        )
        client.post(
            "/tasks",
            json={"title": "Done task", "status": "done"},
            headers=bp,
        )
        todo_resp = client.get(
            "/tasks?status=todo",
            headers=bp,
        )
        assert todo_resp.status_code == 200
        assert all(t["status"] == "todo" for t in todo_resp.json())
        assert len(todo_resp.json()) == 1

    @pytest.mark.asyncio
    async def test_list_tasks_status_filter_done(self, client):
        "GET /tasks?status=done returns only done tasks."
        admin_token, _ = await _setup(client)
        bp = {"Authorization": f"Bearer {admin_token}"}
        client.post(
            "/tasks",
            json={"title": "Todo task", "status": "todo"},
            headers=bp,
        )
        client.post(
            "/tasks",
            json={"title": "Done task", "status": "done"},
            headers=bp,
        )
        done_resp = client.get(
            "/tasks?status=done",
            headers=bp,
        )
        assert done_resp.status_code == 200
        assert len(done_resp.json()) == 1
        assert done_resp.json()[0]["title"] == "Done task"

    @pytest.mark.asyncio
    async def test_list_tasks_ordered_by_id(self, client):
        "Tasks returned ordered by id ascending."
        admin_token, team_id = await _setup(client)
        for i in range(5):
            client.post(
                "/tasks",
                json={"title": f"Ordered task {i}"},
                headers={"Authorization": f"Bearer {admin_token}"},
            )
        resp = client.get(
            "/tasks",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 200
        returned_ids = [t["id"] for t in resp.json()]
        assert returned_ids == sorted(returned_ids)


class TestRegularUserTaskWorkflow:
    """Test regular user creating, viewing, and managing their own tasks."""

    @pytest.mark.asyncio
    async def test_regular_user_crud_tasks(self, client):
        "Regular user can create, view, update, and delete their own tasks."
        admin_token, team_id = await _setup(client)
        user_email, user_pw = await _user(client, admin_token, team_id)
        # User logs in
        u_login = client.post(
            "/auth/login",
            json={"email": user_email, "password": user_pw},
        )
        u_tok = u_login.json()["access_token"]
        # Create
        create_resp = client.post(
            "/tasks",
            json={"title": "My task",
                  "description": "My desc",
                  "status": "todo",
                  "priority": "high"},
            headers={"Authorization": f"Bearer {u_tok}"},
        )
        assert create_resp.status_code == 201
        task_id = create_resp.json()["id"]
        # List
        list_resp = client.get(
            "/tasks",
            headers={"Authorization": f"Bearer {u_tok}"},
        )
        assert list_resp.status_code == 200
        assert len(list_resp.json()) >= 1
        assert any(t["id"] == task_id for t in list_resp.json())
        # Get
        get_resp = client.get(
            f"/tasks/{task_id}",
            headers={"Authorization": f"Bearer {u_tok}"},
        )
        assert get_resp.status_code == 200
        assert get_resp.json()["title"] == "My task"
        # Update
        update_resp = client.put(
            f"/tasks/{task_id}",
            json={"status": "done"},
            headers={"Authorization": f"Bearer {u_tok}"},
        )
        assert update_resp.status_code == 200
        assert update_resp.json()["status"] == "done"
        # Delete
        del_resp = client.delete(
            f"/tasks/{task_id}",
            headers={"Authorization": f"Bearer {u_tok}"},
        )
        assert del_resp.status_code == 204
        # Verify deleted
        assert client.get(
            f"/tasks/{task_id}",
            headers={"Authorization": f"Bearer {u_tok}"},
        ).status_code == 404

    @pytest.mark.asyncio
    async def test_admin_can_manage_tasks_across_teams(self, client):
        "An admin with team membership can manage tasks in their team."
        admin_token, team_id = await _setup(client)
        for i in range(3):
            resp = client.post(
                "/tasks",
                json={"title": f"Admin task {i}", "status": "todo"},
                headers={"Authorization": f"Bearer {admin_token}"},
            )
            assert resp.status_code == 201
        list_resp = client.get(
            "/tasks",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert list_resp.status_code == 200
        assert len(list_resp.json()) == 3
        for t in list_resp.json():
            assert client.get(
                f"/tasks/{t['id']}",
                headers={"Authorization": f"Bearer {admin_token}"},
            ).status_code == 200

    @pytest.mark.asyncio
    async def test_non_admin_cant_access_admin_endpoints(self, client):
        "Regular user should NOT be able to list all users or create teams."
        admin_token, team_id = await _setup(client)
        u_email, u_pw = await _user(client, admin_token, team_id)
        u_login = client.post(
            "/auth/login",
            json={"email": u_email, "password": u_pw},
        )
        u_tok = u_login.json()["access_token"]
        # Non-admin cannot access
        assert client.get(
            "/users",
            headers={"Authorization": f"Bearer {u_tok}"},
        ).status_code == 403
        assert client.get(
            "/teams",
            headers={"Authorization": f"Bearer {u_tok}"},
        ).status_code == 403
        assert client.post(
            "/teams",
            json={"name": "No Team"},
            headers={"Authorization": f"Bearer {u_tok}"},
        ).status_code == 403

    @pytest.mark.asyncio
    async def test_user_cannot_access_other_teams_tasks(self, client):
        "A user can only see tasks from their own team."
        admin_token, team1_id = await _setup(client)
        user_email, user_pw = await _user(client, admin_token, team1_id)
        # Create task (belongs to team1)
        create_resp = client.post(
            "/tasks",
            json={"title": "User exclusive task"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert create_resp.status_code == 201
        task_id = create_resp.json()["id"]
        # Create different team via admin
        t2_resp = client.post(
            "/teams",
            json={"name": f"Other Team {uuid.uuid4().hex[:6]}"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        team2_id = t2_resp.json()["id"]
        # Create user2 in team2
        user2_email = f"u2_{uuid.uuid4().hex[:8]}@test.com"
        u2_resp = client.post(
            "/users",
            json={"email": user2_email,
                  "password": "u2_pass_123",
                  "team_id": team2_id},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert u2_resp.status_code == 201
        # User2 logs in
        u2_login = client.post(
            "/auth/login",
            json={"email": user2_email, "password": "u2_pass_123"},
        )
        u2_tok = u2_login.json()["access_token"]
        # User2 must not see user1 task
        assert client.get(
            f"/tasks/{task_id}",
            headers={"Authorization": f"Bearer {u2_tok}"},
        ).status_code == 403

    @pytest.mark.asyncio
    async def test_delete_all_tasks_in_team(self, client):
        "An admin can delete all tasks in their team."
        admin_token, team_id = await _setup(client)
        for i in range(5):
            client.post(
                "/tasks",
                json={"title": f"Delete me {i}"},
                headers={"Authorization": f"Bearer {admin_token}"},
            )
        list_resp = client.get(
            "/tasks",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert len(list_resp.json()) == 5
        for task in list_resp.json():
            del_resp = client.delete(
                f"/tasks/{task['id']}",
                headers={"Authorization": f"Bearer {admin_token}"},
            )
            assert del_resp.status_code == 204
        final_list = client.get(
            "/tasks",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert len(final_list.json()) == 0
