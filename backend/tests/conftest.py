"""Shared pytest fixtures for AccrediFlow test suite."""
import asyncio
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport

from main import app


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


# ---------------------------------------------------------------------------
# Shared payloads
# ---------------------------------------------------------------------------

@pytest.fixture
def login_payload():
    return {"email": "admin@accredflow.com", "password": "password"}


@pytest.fixture
def user_create_payload():
    return {
        "email": "test.faculty@college.edu",
        "password": "TestPass123!",
        "full_name": "Test Faculty",
        "role": "faculty",
        "institution_id": "test_inst_001",
        "department_id": "test_dept_001",
    }


@pytest.fixture
def campaign_create_payload():
    return {
        "title": "CO Feedback - CS6001 - ODD 2025-26",
        "feedback_type": "co_feedback",
        "template_id": "000000000000000000000001",
        "academic_year": "2025-26",
        "semester": 1,
        "subject_id": "000000000000000000000002",
        "respondent_config": {"type": "student"},
    }
