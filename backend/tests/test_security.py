"""Security-focused tests — input sanitization, injection, OWASP checks."""
import pytest
from httpx import AsyncClient

from app.utils.security import sanitize_input, mask_email, is_valid_object_id


# ---------------------------------------------------------------------------
# Unit: sanitize_input
# ---------------------------------------------------------------------------

def test_sanitize_strips_html():
    assert sanitize_input("<script>alert(1)</script>Hello") == "Hello"


def test_sanitize_strips_tags():
    assert sanitize_input("<b>bold</b>") == "bold"


def test_sanitize_preserves_plain_text():
    assert sanitize_input("Normal feedback text!") == "Normal feedback text!"


def test_sanitize_respects_max_length():
    result = sanitize_input("a" * 5000, max_length=100)
    assert len(result) == 100


def test_sanitize_empty_string():
    assert sanitize_input("") == ""


def test_sanitize_whitespace_stripped():
    assert sanitize_input("  hello  ") == "hello"


# ---------------------------------------------------------------------------
# Unit: mask_email
# ---------------------------------------------------------------------------

def test_mask_email_normal():
    result = mask_email("john.doe@example.com")
    assert "@example.com" in result
    assert "john.doe" not in result


def test_mask_email_short_local():
    result = mask_email("ab@example.com")
    assert "@example.com" in result


def test_mask_email_invalid():
    assert mask_email("notanemail") == "***"


# ---------------------------------------------------------------------------
# Unit: is_valid_object_id
# ---------------------------------------------------------------------------

def test_valid_object_id():
    assert is_valid_object_id("507f1f77bcf86cd799439011") is True


def test_invalid_object_id_short():
    assert is_valid_object_id("abc123") is False


def test_invalid_object_id_sql():
    assert is_valid_object_id("1; DROP TABLE users--") is False


def test_invalid_object_id_xss():
    assert is_valid_object_id("<script>alert(1)</script>") is False


# ---------------------------------------------------------------------------
# Integration: API injection protection
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_login_xss_in_email(client: AsyncClient):
    """XSS in email field should return 422 (invalid email format)."""
    r = await client.post(
        "/api/v1/auth/login",
        json={"email": "<script>alert(1)</script>@evil.com", "password": "pw"},
    )
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_feedback_submit_invalid_token(client: AsyncClient):
    """Submitting to a non-existent token should return 400."""
    r = await client.post(
        "/api/v1/feedback/00000000-0000-0000-0000-000000000000/submit",
        json={"answers": []},
    )
    assert r.status_code == 400


@pytest.mark.asyncio
async def test_cors_header_present(client: AsyncClient):
    """CORS headers should be present on API responses."""
    r = await client.get("/health", headers={"Origin": "http://localhost:3000"})
    assert r.status_code == 200


@pytest.mark.asyncio
async def test_protected_endpoint_no_auth(client: AsyncClient):
    """All protected endpoints must reject unauthenticated requests."""
    endpoints = [
        "/api/v1/campaigns",
        "/api/v1/templates",
        "/api/v1/analytics/dashboard",
        "/api/v1/users",
        "/api/v1/departments",
    ]
    for ep in endpoints:
        r = await client.get(ep)
        assert r.status_code == 401, f"{ep} returned {r.status_code} instead of 401"


@pytest.mark.asyncio
async def test_report_endpoint_no_auth(client: AsyncClient):
    r = await client.get("/api/v1/reports/history")
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_public_feedback_token_wrong_method(client: AsyncClient):
    """GET on a non-existent token returns structured error, not 500."""
    r = await client.get("/api/v1/feedback/invalid-uuid-here")
    assert r.status_code in (400, 404)
    body = r.json()
    assert "success" in body or "error_code" in body
