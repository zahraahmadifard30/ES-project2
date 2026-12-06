import pytest

BOOKS = "/api/v1/books"


@pytest.mark.asyncio
async def test_list_returns_the_seeded_catalog(client):
    response = await client.get(BOOKS)

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 62
    assert body["page"] == 1
    assert body["pageSize"] == 12
    first = body["items"][0]
    assert first["id"] == "b1"
    assert first["discountPercent"] == 20
    assert "search_text" not in first


@pytest.mark.asyncio
async def test_list_is_paginated(client):
    response = await client.get(BOOKS, params={"pageSize": 5, "page": 2})

    body = response.json()
    assert body["total"] == 62
    assert len(body["items"]) == 5
    assert body["page"] == 2


@pytest.mark.asyncio
async def test_search_matches_title(client):
    response = await client.get(BOOKS, params={"q": "شازده"})

    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["id"] == "b9"


@pytest.mark.asyncio
async def test_search_folds_arabic_letters(client):
    response = await client.get(BOOKS, params={"q": "كيمياگر"})

    body = response.json()
    assert [item["id"] for item in body["items"]] == ["b3"]


@pytest.mark.asyncio
async def test_search_uses_zwnj_insensitive_tokens(client):
    response = await client.get(BOOKS, params={"q": "جهان‌های"})

    body = response.json()
    assert [item["id"] for item in body["items"]] == ["b8"]


@pytest.mark.asyncio
async def test_filters_by_category_and_price(client):
    category = await client.get(BOOKS, params={"category": "علمی"})
    free = await client.get(BOOKS, params={"price": "free"})

    assert {item["id"] for item in category.json()["items"]} == {"b7", "b8", "kb02", "kb50"}
    assert [item["id"] for item in free.json()["items"]] == ["b9"]


@pytest.mark.asyncio
async def test_unknown_filter_returns_empty_page(client):
    response = await client.get(BOOKS, params={"q": "چیزی که نیست"})

    body = response.json()
    assert body["total"] == 0
    assert body["items"] == []


@pytest.mark.asyncio
async def test_detail_hides_paid_content_from_guests(client):
    response = await client.get(f"{BOOKS}/b1")

    assert response.status_code == 200
    body = response.json()
    assert body["isOwned"] is False
    assert body["content"] is None
    assert body["toc"]


@pytest.mark.asyncio
async def test_detail_exposes_free_book_content(client):
    response = await client.get(f"{BOOKS}/b9")

    assert response.json()["content"]


@pytest.mark.asyncio
async def test_detail_marks_owned_books_for_the_owner(client, auth_headers):
    response = await client.get(f"{BOOKS}/b1", headers=auth_headers)

    body = response.json()
    assert body["isOwned"] is True
    assert body["content"]


@pytest.mark.asyncio
async def test_detail_404(client):
    response = await client.get(f"{BOOKS}/nope")

    assert response.status_code == 404
    assert response.json()["detail"] == "کتاب پیدا نشد."


@pytest.mark.asyncio
async def test_home_returns_four_curated_sections(client):
    response = await client.get("/api/v1/home")

    assert response.status_code == 200
    sections = response.json()["sections"]
    assert [section["id"] for section in sections] == [
        "new",
        "bestsellers",
        "discounted",
        "offers",
    ]
    assert all(section["books"] for section in sections)
    assert any(book["id"].startswith("kb") for section in sections for book in section["books"])


@pytest.mark.asyncio
async def test_catalog_adds_fifty_ketabrah_titles(client):
    first = (await client.get(BOOKS, params={"pageSize": 50, "page": 1})).json()
    second = (await client.get(BOOKS, params={"pageSize": 50, "page": 2})).json()

    imported = [
        item for item in first["items"] + second["items"] if item["id"].startswith("kb")
    ]
    assert first["total"] == 62
    assert len(imported) == 50
    assert {item["publisher"] for item in imported} == {"انتشارات کتابراه"}
    assert all(item["description"] and item["toc"] for item in imported)
    assert {item["id"] for item in imported} == {f"kb{index:02d}" for index in range(1, 51)}


@pytest.mark.asyncio
async def test_search_finds_an_imported_title(client):
    response = await client.get(BOOKS, params={"q": "قطار نیمه شب"})

    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["id"].startswith("kb")


@pytest.mark.asyncio
async def test_categories(client):
    response = await client.get("/api/v1/categories")

    assert response.json() == ["رمان", "روانشناسی", "علمی", "کودک", "مجلات"]
