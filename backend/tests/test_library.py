import pytest

ME = "/api/v1/me"


@pytest.mark.asyncio
async def test_library_requires_auth(client):
    assert (await client.get(f"{ME}/library")).status_code == 401
    assert (await client.get(f"{ME}/favorites")).status_code == 401
    assert (await client.get(f"{ME}/wallet")).status_code == 401


@pytest.mark.asyncio
async def test_demo_library_has_three_books_with_progress(client, auth_headers):
    response = await client.get(f"{ME}/library", headers=auth_headers)

    assert response.status_code == 200
    items = response.json()
    assert {item["bookId"] for item in items} == {"b1", "b9", "b3"}
    progress = {item["bookId"]: item["progress"] for item in items}
    assert progress["b1"] == 45
    assert all(item["book"]["title"] for item in items)


@pytest.mark.asyncio
async def test_favorites_list_and_toggle(client, auth_headers):
    initial = await client.get(f"{ME}/favorites", headers=auth_headers)
    assert {book["id"] for book in initial.json()} == {"b2", "b7", "b12"}

    added = await client.post(f"{ME}/favorites", headers=auth_headers, json={"bookId": "b5"})
    assert added.status_code == 201
    assert added.json()["id"] == "b5"

    after_add = await client.get(f"{ME}/favorites", headers=auth_headers)
    assert len(after_add.json()) == 4

    removed = await client.delete(f"{ME}/favorites/b5", headers=auth_headers)
    assert removed.status_code == 204

    after_remove = await client.get(f"{ME}/favorites", headers=auth_headers)
    assert len(after_remove.json()) == 3


@pytest.mark.asyncio
async def test_favorite_unknown_book(client, auth_headers):
    response = await client.post(f"{ME}/favorites", headers=auth_headers, json={"bookId": "nope"})

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_progress_update_persists(client, auth_headers):
    response = await client.put(
        f"{ME}/library/b1/progress", headers=auth_headers, json={"progress": 72}
    )

    assert response.status_code == 200
    assert response.json()["progress"] == 72

    items = (await client.get(f"{ME}/library", headers=auth_headers)).json()
    progress = {item["bookId"]: item["progress"] for item in items}
    assert progress["b1"] == 72


@pytest.mark.asyncio
async def test_progress_rejects_unowned_book(client, auth_headers):
    response = await client.put(
        f"{ME}/library/b2/progress", headers=auth_headers, json={"progress": 10}
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_progress_validates_range(client, auth_headers):
    response = await client.put(
        f"{ME}/library/b1/progress", headers=auth_headers, json={"progress": 140}
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_content_requires_ownership_for_paid_books(client, auth_headers):
    assert (await client.get(f"{ME}/books/b2/content", headers=auth_headers)).status_code == 403
    assert (await client.get(f"{ME}/books/b1/content", headers=auth_headers)).status_code == 200


@pytest.mark.asyncio
async def test_content_of_free_book_is_available(client, auth_headers):
    response = await client.get(f"{ME}/books/b9/content", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["bookId"] == "b9"
    assert body["content"]
    assert body["progress"] == 100
