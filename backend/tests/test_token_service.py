"""Unit tests for token service logic."""
import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch


def test_generate_token_is_uuid():
    import uuid
    from app.services.token_service import _generate_token
    token = _generate_token()
    parsed = uuid.UUID(token, version=4)
    assert str(parsed) == token


def test_get_expiry_student():
    from app.services.token_service import _get_expiry
    expiry = _get_expiry("student")
    assert expiry > datetime.utcnow()
    delta = expiry - datetime.utcnow()
    assert delta.days >= 29


def test_get_expiry_alumni():
    from app.services.token_service import _get_expiry
    expiry = _get_expiry("alumni")
    delta = expiry - datetime.utcnow()
    assert delta.days >= 59


def test_get_expiry_external():
    from app.services.token_service import _get_expiry
    expiry = _get_expiry("recruiter")
    delta = expiry - datetime.utcnow()
    assert delta.days >= 89


def test_get_expiry_parent():
    from app.services.token_service import _get_expiry
    expiry = _get_expiry("parent")
    assert expiry > datetime.utcnow()


def test_tokens_are_unique():
    from app.services.token_service import _generate_token
    tokens = {_generate_token() for _ in range(100)}
    assert len(tokens) == 100
