import pytest


@pytest.mark.asyncio
async def test_login_success(client):
    response = await client.post(
        "/api/v1/auth/token",
        headers={"X-API-Key": "super-secret-api-key"},
    )

    assert response.status_code == 200
    data = response.json()

    assert "access_token" in data
    assert "refresh_token" in data


@pytest.mark.asyncio
async def test_login_invalid_api_key(client):
    response = await client.post(
        "/api/v1/auth/token",
        headers={"X-API-Key": "wrong"},
    )

    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_projects_success(client):
    login = await client.post(
        "/api/v1/auth/token",
        headers={"X-API-Key": "super-secret-api-key"},
    )
    token = login.json()["access_token"]

    response = await client.get(
        "/api/v1/projects/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


@pytest.mark.asyncio
async def test_get_projects_without_token(client):
    response = await client.get("/api/v1/projects/")
    assert response.status_code == 403 or response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_token(client):
    login = await client.post(
        "/api/v1/auth/token",
        headers={"X-API-Key": "super-secret-api-key"},
    )

    refresh_token = login.json()["refresh_token"]

    response = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


@pytest.mark.asyncio
async def test_refresh_invalid_token(client):
    response = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "invalid"},
    )

    assert response.status_code == 401