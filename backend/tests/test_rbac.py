"""FEAT-027 — roles, permissions and audit trail (RBAC)."""

import pytest

ADMIN = "/api/v1/admin"
SUPER_EMAIL = "admin@example.com"
SUPER_PASSWORD = "admin12345"
STAFF_EMAIL = "reza@example.com"
STAFF_PASSWORD = "password123"
MEMBER_EMAIL = "sara@example.com"
MEMBER_PASSWORD = "password123"


async def _login(client, email: str, password: str) -> dict[str, str]:
    response = await client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['accessToken']}"}


@pytest.fixture
async def super_headers(client):
    return await _login(client, SUPER_EMAIL, SUPER_PASSWORD)


@pytest.fixture
async def staff_headers(client):
    return await _login(client, STAFF_EMAIL, STAFF_PASSWORD)


@pytest.fixture
async def member_headers(client):
    return await _login(client, MEMBER_EMAIL, MEMBER_PASSWORD)


async def _roles(client, headers) -> dict[str, dict]:
    response = await client.get(f"{ADMIN}/roles", headers=headers)
    assert response.status_code == 200, response.text
    return {role["key"]: role for role in response.json()}


async def _user_id(client, headers, email: str) -> int:
    response = await client.get(f"{ADMIN}/users", headers=headers)
    assert response.status_code == 200, response.text
    return next(row["id"] for row in response.json() if row["email"] == email)


@pytest.mark.asyncio
async def test_member_has_no_admin_panel_permission(client, member_headers):
    stats = await client.get(f"{ADMIN}/stats", headers=member_headers)
    roles = await client.get(f"{ADMIN}/roles", headers=member_headers)

    assert stats.status_code == 403
    assert "مجوز" in stats.json()["detail"]
    assert roles.status_code == 403


@pytest.mark.asyncio
async def test_me_reports_roles_and_permissions(client, staff_headers, member_headers):
    staff = (await client.get("/api/v1/auth/me", headers=staff_headers)).json()
    member = (await client.get("/api/v1/auth/me", headers=member_headers)).json()

    assert set(staff["roles"]) == {"content_manager", "support_agent"}
    assert "books.create" in staff["permissions"]
    assert "users.read" in staff["permissions"]
    assert "roles.manage" not in staff["permissions"]

    assert member["roles"] == ["member"]
    assert "library.read" in member["permissions"]
    assert "dashboard.view" not in member["permissions"]


@pytest.mark.asyncio
async def test_permissions_are_separate_from_the_legacy_role_column(client, staff_headers):
    # content_manager may write the catalog but never touches accounts or roles.
    create_book = await client.post(
        f"{ADMIN}/books",
        json={
            "title": "کتاب آزمون دسترسی",
            "author": "نویسنده",
            "publisher": "ناشر",
            "category": "رمان",
            "price": 10000,
        },
        headers=staff_headers,
    )
    roles = await client.get(f"{ADMIN}/roles", headers=staff_headers)
    new_role = await client.post(
        f"{ADMIN}/roles",
        json={"key": "librarian", "name": "کتابدار", "permissions": ["books.read"]},
        headers=staff_headers,
    )

    assert create_book.status_code == 201, create_book.text
    assert roles.status_code == 403
    assert new_role.status_code == 403


@pytest.mark.asyncio
async def test_role_lifecycle(client, super_headers):
    created = await client.post(
        f"{ADMIN}/roles",
        json={
            "key": "librarian",
            "name": "کتابدار",
            "description": "فقط فهرست کتاب‌ها",
            "permissions": ["books.read", "stats.read"],
        },
        headers=super_headers,
    )
    assert created.status_code == 201, created.text
    role = created.json()
    assert role["key"] == "librarian"
    assert set(role["permissions"]) == {"books.read", "stats.read"}
    assert role["isSystem"] is False

    patched = await client.patch(
        f"{ADMIN}/roles/{role['id']}",
        json={"name": "کتابدار ارشد", "isActive": True},
        headers=super_headers,
    )
    assert patched.status_code == 200
    assert patched.json()["name"] == "کتابدار ارشد"

    trimmed = await client.put(
        f"{ADMIN}/roles/{role['id']}/permissions",
        json={"permissions": ["books.read"]},
        headers=super_headers,
    )
    assert trimmed.status_code == 200
    assert trimmed.json()["permissions"] == ["books.read"]

    removed = await client.delete(f"{ADMIN}/roles/{role['id']}", headers=super_headers)
    assert removed.status_code == 204
    assert "librarian" not in await _roles(client, super_headers)


@pytest.mark.asyncio
async def test_role_validation(client, super_headers):
    duplicate = await client.post(
        f"{ADMIN}/roles",
        json={"key": "member", "name": "تکراری", "permissions": []},
        headers=super_headers,
    )
    unknown_permission = await client.post(
        f"{ADMIN}/roles",
        json={"key": "ghost", "name": "ناموجود", "permissions": ["books.fly"]},
        headers=super_headers,
    )

    assert duplicate.status_code == 409
    assert unknown_permission.status_code == 422


@pytest.mark.asyncio
async def test_system_super_admin_permissions_are_locked(client, super_headers):
    roles = await _roles(client, super_headers)
    response = await client.put(
        f"{ADMIN}/roles/{roles['super_admin']['id']}/permissions",
        json={"permissions": ["books.read"]},
        headers=super_headers,
    )

    assert response.status_code == 400
    assert "سیستمی" in response.json()["detail"]


@pytest.mark.asyncio
async def test_system_role_cannot_be_deleted(client, super_headers):
    roles = await _roles(client, super_headers)
    response = await client.delete(f"{ADMIN}/roles/{roles['member']['id']}", headers=super_headers)

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_assigning_roles_changes_api_access(client, super_headers):
    await client.post(
        "/api/v1/auth/register",
        json={"email": "mohsen@example.com", "fullName": "محسن رضایی", "password": "password123"},
    )
    user_id = await _user_id(client, super_headers, "mohsen@example.com")

    granted = await client.put(
        f"{ADMIN}/users/{user_id}/roles",
        json={"roleKeys": ["content_manager"]},
        headers=super_headers,
    )
    assert granted.status_code == 200, granted.text
    assert granted.json()["roles"] == ["content_manager"]

    headers = await _login(client, "mohsen@example.com", "password123")
    assert (await client.get(f"{ADMIN}/stats", headers=headers)).status_code == 200

    revoked = await client.put(
        f"{ADMIN}/users/{user_id}/roles",
        json={"roleKeys": ["member"]},
        headers=super_headers,
    )
    assert revoked.status_code == 200

    headers = await _login(client, "mohsen@example.com", "password123")
    assert (await client.get(f"{ADMIN}/stats", headers=headers)).status_code == 403


@pytest.mark.asyncio
async def test_unknown_role_key_is_rejected(client, super_headers):
    user_id = await _user_id(client, super_headers, MEMBER_EMAIL)
    response = await client.put(
        f"{ADMIN}/users/{user_id}/roles",
        json={"roleKeys": ["does-not-exist"]},
        headers=super_headers,
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_last_super_admin_cannot_be_demoted(client, super_headers):
    admin_id = await _user_id(client, super_headers, SUPER_EMAIL)
    response = await client.put(
        f"{ADMIN}/users/{admin_id}/roles",
        json={"roleKeys": ["member"]},
        headers=super_headers,
    )

    assert response.status_code == 400
    assert "مدیر سیستم" in response.json()["detail"]


@pytest.mark.asyncio
async def test_role_changes_are_written_to_the_audit_log(client, super_headers):
    user_id = await _user_id(client, super_headers, MEMBER_EMAIL)
    await client.put(
        f"{ADMIN}/users/{user_id}/roles",
        json={"roleKeys": ["member", "support_agent"]},
        headers=super_headers,
    )

    response = await client.get(f"{ADMIN}/audit", headers=super_headers)

    assert response.status_code == 200
    entries = response.json()
    latest = entries[0]
    assert latest["action"] == "user.roles.updated"
    assert latest["actorEmail"] == SUPER_EMAIL
    assert latest["entityId"] == str(user_id)
    assert "support_agent" in latest["detail"]


@pytest.mark.asyncio
async def test_member_cannot_read_the_audit_log(client, member_headers):
    response = await client.get(f"{ADMIN}/audit", headers=member_headers)

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_permission_catalog_is_exposed_for_the_matrix(client, super_headers):
    response = await client.get(f"{ADMIN}/permissions", headers=super_headers)

    assert response.status_code == 200
    keys = {row["key"] for row in response.json()}
    assert {"books.read", "books.create", "roles.manage", "users.roles.manage"} <= keys
