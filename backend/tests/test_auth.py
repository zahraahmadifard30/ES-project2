import pytest

from app.db.seed import DEMO_EMAIL, DEMO_PASSWORD

REGISTER = "/api/v1/auth/register"
LOGIN = "/api/v1/auth/login"
ME = "/api/v1/auth/me"


@pytest.mark.asyncio
async def test_register_returns_token_and_camel_case_user(client):
    response = await client.post(
        REGISTER,
        json={
            "email": "New.User@Example.com",
            "fullName": "کاربر تازه",
            "password": "secret123",
        },
    )

    assert response.status_code == 201, response.text
    body = response.json()
    assert body["tokenType"] == "bearer"
    assert body["accessToken"]
    assert body["user"]["email"] == "new.user@example.com"
    assert body["user"]["fullName"] == "کاربر تازه"
    assert body["user"]["role"] == "user"
    assert "password_hash" not in body["user"]


@pytest.mark.asyncio
async def test_register_rejects_duplicate_email(client):
    response = await client.post(
        REGISTER,
        json={"email": DEMO_EMAIL, "fullName": "تکراری", "password": "secret123"},
    )

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_register_validates_password_length(client):
    response = await client.post(
        REGISTER,
        json={"email": "short@example.com", "fullName": "کوتاه", "password": "123"},
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_with_demo_account(client):
    response = await client.post(LOGIN, json={"email": DEMO_EMAIL, "password": DEMO_PASSWORD})

    assert response.status_code == 200
    assert response.json()["user"]["email"] == DEMO_EMAIL


@pytest.mark.asyncio
async def test_login_with_wrong_password_is_rejected(client):
    response = await client.post(LOGIN, json={"email": DEMO_EMAIL, "password": "wrong-pass"})

    assert response.status_code == 401
    assert response.json()["detail"] == "ایمیل یا رمز عبور نادرست است."


@pytest.mark.asyncio
async def test_me_requires_a_token(client):
    response = await client.get(ME)

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_me_returns_the_token_owner(client, auth_headers):
    response = await client.get(ME, headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["email"] == DEMO_EMAIL


@pytest.mark.asyncio
async def test_me_rejects_a_garbage_token(client):
    response = await client.get(ME, headers={"Authorization": "Bearer not-a-token"})

    assert response.status_code == 401
