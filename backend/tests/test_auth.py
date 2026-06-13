"""Unit + integration tests for authentication endpoints."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    r = await client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "healthy"
    assert "app" in data


@pytest.mark.asyncio
async def test_login_missing_fields(client: AsyncClient):
    r = await client.post("/api/v1/auth/login", json={})
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_login_invalid_email_format(client: AsyncClient):
    r = await client.post("/api/v1/auth/login", json={"email": "notanemail", "password": "pw"})
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_login_wrong_credentials(client: AsyncClient):
    r = await client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@nowhere.com", "password": "wrongpassword"},
    )
    assert r.status_code in (401, 423)


@pytest.mark.asyncio
async def test_me_unauthenticated(client: AsyncClient):
    r = await client.get("/api/v1/auth/me")
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_refresh_invalid_token(client: AsyncClient):
    r = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "totally.invalid.token"},
    )
    assert r.status_code in (401, 400)


@pytest.mark.asyncio
async def test_forgot_password_always_succeeds(client: AsyncClient):
    """Forgot password should always return 200 to prevent email enumeration."""
    r = await client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "nonexistent@nowhere.com"},
    )
    assert r.status_code == 200
    assert r.json()["success"] is True
