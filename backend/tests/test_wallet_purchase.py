import pytest

ME = "/api/v1/me"


@pytest.mark.asyncio
async def test_wallet_returns_balance_and_history(client, auth_headers):
    response = await client.get(f"{ME}/wallet", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["balance"] == 320000
    assert len(body["transactions"]) == 3
    assert body["transactions"][0]["title"] == "شارژ کیف پول"
    assert any(item["amount"] < 0 for item in body["transactions"])


@pytest.mark.asyncio
async def test_top_up_increases_the_balance(client, auth_headers):
    response = await client.post(f"{ME}/wallet/topup", headers=auth_headers, json={"amount": 50000})

    assert response.status_code == 200
    body = response.json()
    assert body["balance"] == 370000
    assert body["transactions"][0]["amount"] == 50000


@pytest.mark.asyncio
async def test_top_up_rejects_non_positive_amount(client, auth_headers):
    response = await client.post(f"{ME}/wallet/topup", headers=auth_headers, json={"amount": 0})

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_purchase_debits_wallet_and_fills_library(client, auth_headers):
    response = await client.post(f"{ME}/orders", headers=auth_headers, json={"bookIds": ["b2"]})

    assert response.status_code == 201, response.text
    body = response.json()
    assert body["balance"] == 320000 - 245000
    assert body["order"]["total"] == 245000
    assert body["order"]["status"] == "paid"
    assert body["order"]["bookIds"] == ["b2"]
    assert body["order"]["code"].startswith("ORD-")

    library = (await client.get(f"{ME}/library", headers=auth_headers)).json()
    assert "b2" in {item["bookId"] for item in library}

    wallet = (await client.get(f"{ME}/wallet", headers=auth_headers)).json()
    assert wallet["balance"] == 75000
    assert wallet["transactions"][0]["amount"] == -245000


@pytest.mark.asyncio
async def test_purchase_uses_the_discounted_price(client, auth_headers):
    response = await client.post(f"{ME}/orders", headers=auth_headers, json={"bookIds": ["b4"]})

    # 95,000 with a 15% discount.
    assert response.json()["order"]["total"] == 80750


@pytest.mark.asyncio
async def test_purchase_rejects_insufficient_balance(client, auth_headers):
    # 210,000 + 178,000 is more than the seeded 320,000 balance.
    response = await client.post(
        f"{ME}/orders", headers=auth_headers, json={"bookIds": ["b7", "b8"]}
    )

    assert response.status_code == 400
    assert "کیف پول" in response.json()["detail"]

    wallet = (await client.get(f"{ME}/wallet", headers=auth_headers)).json()
    assert wallet["balance"] == 320000


@pytest.mark.asyncio
async def test_second_purchase_of_the_same_book_is_rejected(client, auth_headers):
    first = await client.post(f"{ME}/orders", headers=auth_headers, json={"bookIds": ["b3"]})
    assert first.status_code == 409  # already in the seeded library

    fresh = await client.post(f"{ME}/orders", headers=auth_headers, json={"bookIds": ["b5"]})
    assert fresh.status_code == 201
    again = await client.post(f"{ME}/orders", headers=auth_headers, json={"bookIds": ["b5"]})
    assert again.status_code == 409


@pytest.mark.asyncio
async def test_free_book_needs_no_balance(client):
    registered = await client.post(
        "/api/v1/auth/register",
        json={"email": "free@example.com", "fullName": "خواننده رایگان", "password": "secret123"},
    )
    headers = {"Authorization": f"Bearer {registered.json()['accessToken']}"}

    response = await client.post(f"{ME}/orders", headers=headers, json={"bookIds": ["b9"]})

    assert response.status_code == 201
    assert response.json()["order"]["total"] == 0
    assert response.json()["balance"] == 0

    library = (await client.get(f"{ME}/library", headers=headers)).json()
    assert [item["bookId"] for item in library] == ["b9"]


@pytest.mark.asyncio
async def test_purchase_unknown_book(client, auth_headers):
    response = await client.post(f"{ME}/orders", headers=auth_headers, json={"bookIds": ["nope"]})

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_purchase_charges_the_catalog_price(client, auth_headers):
    response = await client.post(f"{ME}/orders", headers=auth_headers, json={"bookIds": ["b10"]})

    assert response.status_code == 201
    assert response.json()["order"]["total"] == 88000
    assert response.json()["balance"] == 320000 - 88000


@pytest.mark.asyncio
async def test_orders_are_listed_newest_first(client, auth_headers):
    await client.post(f"{ME}/orders", headers=auth_headers, json={"bookIds": ["b5"]})
    await client.post(f"{ME}/orders", headers=auth_headers, json={"bookIds": ["b6"]})

    response = await client.get(f"{ME}/orders", headers=auth_headers)

    assert response.status_code == 200
    orders = response.json()
    assert len(orders) == 2
    assert orders[0]["bookIds"] == ["b6"]
