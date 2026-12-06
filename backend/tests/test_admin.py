import pytest

ADMIN = "/api/v1/admin"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "admin12345"
USER_EMAIL = "sara@example.com"
USER_PASSWORD = "password123"


async def _login(client, email: str, password: str) -> dict[str, str]:
    response = await client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['accessToken']}"}


@pytest.fixture
async def admin_headers(client):
    return await _login(client, ADMIN_EMAIL, ADMIN_PASSWORD)


async def _user_id(client, headers, email: str) -> int:
    response = await client.get(f"{ADMIN}/users", headers=headers)
    assert response.status_code == 200, response.text
    return next(row["id"] for row in response.json() if row["email"] == email)


BOOK_PAYLOAD = {
    "title": "هنر شفاف اندیشیدن",
    "author": "رولف دوبلی",
    "publisher": "نشر چشمه",
    "category": "روانشناسی",
    "price": 150000,
    "discountPercent": 10,
    "description": "خطاهای فکری رایج و راه پرهیز از آن‌ها.",
    "toc": ["خطای اول", "خطای دوم"],
    "sample": "آنچه می‌بینید همیشه همهٔ واقعیت نیست.",
}


@pytest.mark.asyncio
async def test_admin_routes_require_authentication(client):
    for path in (f"{ADMIN}/stats", f"{ADMIN}/books", f"{ADMIN}/users"):
        response = await client.get(path)
        assert response.status_code == 401, path

    created = await client.post(f"{ADMIN}/books", json=BOOK_PAYLOAD)
    assert created.status_code == 401


@pytest.mark.asyncio
async def test_regular_user_is_forbidden(client, auth_headers):
    stats = await client.get(f"{ADMIN}/stats", headers=auth_headers)
    books = await client.get(f"{ADMIN}/books", headers=auth_headers)
    users = await client.get(f"{ADMIN}/users", headers=auth_headers)
    created = await client.post(f"{ADMIN}/books", json=BOOK_PAYLOAD, headers=auth_headers)

    assert stats.status_code == 403
    assert stats.json()["detail"] == "این بخش فقط برای مدیران سایت است."
    assert books.status_code == 403
    assert users.status_code == 403
    assert created.status_code == 403


@pytest.mark.asyncio
async def test_stats_report_catalog_and_account_totals(client, admin_headers):
    response = await client.get(f"{ADMIN}/stats", headers=admin_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["totalBooks"] == 62
    assert body["totalUsers"] == 2
    assert body["totalOrders"] == 0
    assert body["revenue"] == 0
    assert body["totalLibraryItems"] == 3
    assert body["recentOrders"] == []


@pytest.mark.asyncio
async def test_stats_follow_new_orders(client, admin_headers):
    user_headers = await _login(client, USER_EMAIL, USER_PASSWORD)
    purchase = await client.post(
        "/api/v1/me/orders", json={"bookIds": ["b2"]}, headers=user_headers
    )
    assert purchase.status_code == 201, purchase.text

    body = (await client.get(f"{ADMIN}/stats", headers=admin_headers)).json()

    assert body["totalOrders"] == 1
    assert body["revenue"] == 245000
    assert body["totalLibraryItems"] == 4
    assert len(body["recentOrders"]) == 1
    latest = body["recentOrders"][0]
    assert latest["code"] == "ORD-1001"
    assert latest["customerEmail"] == USER_EMAIL
    assert latest["total"] == 245000
    assert latest["bookCount"] == 1


@pytest.mark.asyncio
async def test_list_books_supports_search_and_pagination(client, admin_headers):
    page = await client.get(f"{ADMIN}/books", params={"pageSize": 5}, headers=admin_headers)
    found = await client.get(f"{ADMIN}/books", params={"q": "شازده"}, headers=admin_headers)

    body = page.json()
    assert body["total"] == 62
    assert len(body["items"]) == 5
    assert [item["id"] for item in found.json()["items"]] == ["b9"]


@pytest.mark.asyncio
async def test_create_book_generates_id_and_is_publicly_searchable(client, admin_headers):
    response = await client.post(f"{ADMIN}/books", json=BOOK_PAYLOAD, headers=admin_headers)

    assert response.status_code == 201, response.text
    body = response.json()
    assert body["id"] == "b13"
    assert body["discountPercent"] == 10
    assert body["title"] == BOOK_PAYLOAD["title"]

    public = await client.get("/api/v1/books", params={"q": "شفاف اندیشیدن"})
    assert [item["id"] for item in public.json()["items"]] == ["b13"]

    detail = await client.get("/api/v1/books/b13")
    assert detail.status_code == 200
    assert detail.json()["toc"] == BOOK_PAYLOAD["toc"]


@pytest.mark.asyncio
async def test_create_book_validation(client, admin_headers):
    missing_title = await client.post(
        f"{ADMIN}/books",
        json={**BOOK_PAYLOAD, "title": ""},
        headers=admin_headers,
    )
    negative_price = await client.post(
        f"{ADMIN}/books",
        json={**BOOK_PAYLOAD, "price": -1},
        headers=admin_headers,
    )

    assert missing_title.status_code == 422
    assert negative_price.status_code == 422


@pytest.mark.asyncio
async def test_update_book_changes_fields_and_search_text(client, admin_headers):
    response = await client.put(
        f"{ADMIN}/books/b1",
        json={"title": "صد سال تنهایی (ویرایش جدید)", "price": 210000, "discountPercent": 50},
        headers=admin_headers,
    )

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["title"] == "صد سال تنهایی (ویرایش جدید)"
    assert body["price"] == 210000
    assert body["discountPercent"] == 50

    search = await client.get("/api/v1/books", params={"q": "ویرایش جدید"})
    assert [item["id"] for item in search.json()["items"]] == ["b1"]


@pytest.mark.asyncio
async def test_update_unknown_book_is_404(client, admin_headers):
    response = await client.put(
        f"{ADMIN}/books/nope", json={"price": 1000}, headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "کتاب پیدا نشد."


@pytest.mark.asyncio
async def test_delete_book_removes_it(client, admin_headers):
    response = await client.delete(f"{ADMIN}/books/b12", headers=admin_headers)

    assert response.status_code == 204
    assert (await client.get("/api/v1/books/b12")).status_code == 404


@pytest.mark.asyncio
async def test_delete_book_in_an_order_is_refused(client, admin_headers):
    user_headers = await _login(client, USER_EMAIL, USER_PASSWORD)
    await client.post("/api/v1/me/orders", json={"bookIds": ["b2"]}, headers=user_headers)

    response = await client.delete(f"{ADMIN}/books/b2", headers=admin_headers)

    assert response.status_code == 409
    assert "سفارش" in response.json()["detail"]
    assert (await client.get("/api/v1/books/b2")).status_code == 200


@pytest.mark.asyncio
async def test_list_users_reports_roles_and_activity(client, admin_headers):
    response = await client.get(f"{ADMIN}/users", headers=admin_headers)

    assert response.status_code == 200
    rows = response.json()
    by_email = {row["email"]: row for row in rows}
    assert by_email[ADMIN_EMAIL]["role"] == "admin"
    assert by_email[USER_EMAIL]["role"] == "user"
    assert by_email[USER_EMAIL]["isActive"] is True
    assert by_email[USER_EMAIL]["libraryCount"] == 3


@pytest.mark.asyncio
async def test_patch_promotes_user_to_admin(client, admin_headers):
    registered = await client.post(
        "/api/v1/auth/register",
        json={"email": "editor@example.com", "fullName": "ویرایشگر", "password": "password123"},
    )
    assert registered.status_code == 201

    editor_id = await _user_id(client, admin_headers, "editor@example.com")
    response = await client.patch(
        f"{ADMIN}/users/{editor_id}", json={"role": "admin"}, headers=admin_headers
    )

    assert response.status_code == 200, response.text
    assert response.json()["role"] == "admin"
    headers = await _login(client, "editor@example.com", "password123")
    assert (await client.get(f"{ADMIN}/stats", headers=headers)).status_code == 200


@pytest.mark.asyncio
async def test_blocked_user_cannot_log_in_or_reuse_a_token(client, admin_headers):
    user_headers = await _login(client, USER_EMAIL, USER_PASSWORD)
    user_id = await _user_id(client, admin_headers, USER_EMAIL)

    response = await client.patch(
        f"{ADMIN}/users/{user_id}", json={"isActive": False}, headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["isActive"] is False
    assert (await client.get("/api/v1/auth/me", headers=user_headers)).status_code == 401
    blocked = await client.post(
        "/api/v1/auth/login", json={"email": USER_EMAIL, "password": USER_PASSWORD}
    )
    assert blocked.status_code == 403


@pytest.mark.asyncio
async def test_admin_cannot_demote_or_block_self(client, admin_headers):
    admin_id = await _user_id(client, admin_headers, ADMIN_EMAIL)
    demote = await client.patch(
        f"{ADMIN}/users/{admin_id}", json={"role": "user"}, headers=admin_headers
    )
    block = await client.patch(
        f"{ADMIN}/users/{admin_id}", json={"isActive": False}, headers=admin_headers
    )

    assert demote.status_code == 400
    assert block.status_code == 400
    assert (await client.get(f"{ADMIN}/stats", headers=admin_headers)).status_code == 200


@pytest.mark.asyncio
async def test_patch_unknown_user_is_404(client, admin_headers):
    response = await client.patch(
        f"{ADMIN}/users/999", json={"role": "user"}, headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "کاربر پیدا نشد."
