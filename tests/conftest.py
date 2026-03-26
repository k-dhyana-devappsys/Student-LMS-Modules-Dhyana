"""Pytest fixtures for the LMS test suite.

Provides shared fixtures for async database sessions, HTTP test clients,
authenticated user contexts, and factory functions for creating test data.

Usage:
    All fixtures are automatically available to any test in the tests/ directory.
    Import specific factories when needed for custom test data setup.
"""

import asyncio
import uuid
from collections.abc import AsyncGenerator
from typing import Any

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

# TODO: Import the actual app and base model once available
# from src.main import app
# from src.shared.base_model import Base


# ---------------------------------------------------------------------------
# Event loop fixture (required for async tests with pytest-asyncio)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def event_loop():
    """Create a session-scoped event loop for async tests.

    TODO: Adjust scope if tests need isolation per module.
    """
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# ---------------------------------------------------------------------------
# Database fixtures
# ---------------------------------------------------------------------------

TEST_DATABASE_URL = "postgresql+asyncpg://lms_test:lms_test@localhost:5432/lms_test"


@pytest_asyncio.fixture(scope="session")
async def async_engine():
    """Create a session-scoped async SQLAlchemy engine for the test database.

    TODO: Use testcontainers-python for ephemeral PostgreSQL instances.
    """
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)

    # TODO: Create all tables at session start
    # async with engine.begin() as conn:
    #     await conn.run_sync(Base.metadata.create_all)

    yield engine

    # TODO: Drop all tables at session end
    # async with engine.begin() as conn:
    #     await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(async_engine) -> AsyncGenerator[AsyncSession, None]:
    """Provide a transactional async database session for each test.

    Each test runs inside a transaction that is rolled back after the test,
    ensuring test isolation without schema recreation overhead.

    TODO: Implement savepoint-based isolation for nested transactions.
    """
    session_factory = async_sessionmaker(async_engine, expire_on_commit=False)
    async with session_factory() as session:
        async with session.begin():
            yield session
            await session.rollback()


# ---------------------------------------------------------------------------
# HTTP client fixtures
# ---------------------------------------------------------------------------

@pytest_asyncio.fixture
async def test_client() -> AsyncGenerator[AsyncClient, None]:
    """Provide an async HTTP client for testing API endpoints.

    TODO: Override dependency injection to use test database session.
    """
    # TODO: Uncomment when app is available
    # transport = ASGITransport(app=app)
    # async with AsyncClient(transport=transport, base_url="http://test") as client:
    #     yield client
    yield None  # Placeholder until app is wired up


@pytest_asyncio.fixture
async def authenticated_client(test_client) -> AsyncGenerator[AsyncClient, None]:
    """Provide an authenticated HTTP client with a valid JWT token.

    TODO: Generate a real JWT or mock the auth dependency.
    """
    # TODO: Add authorization header with test token
    # test_client.headers["Authorization"] = f"Bearer {test_token}"
    yield test_client


# ---------------------------------------------------------------------------
# Auth token factories
# ---------------------------------------------------------------------------

def make_auth_token(
    user_id: str | None = None,
    email: str = "testuser@example.com",
    roles: list[str] | None = None,
) -> str:
    """Generate a JWT token for testing purposes.

    TODO: Use the same JWT signing logic as the auth module.

    Args:
        user_id: The user ID to encode in the token. Auto-generated if None.
        email: The user email to encode.
        roles: List of role names to include.

    Returns:
        str: A signed JWT token string.
    """
    # TODO: Implement real JWT generation
    # import jwt
    # payload = {
    #     "sub": user_id or str(uuid.uuid4()),
    #     "email": email,
    #     "roles": roles or ["learner"],
    #     "exp": datetime.utcnow() + timedelta(hours=1),
    # }
    # return jwt.encode(payload, "test-secret", algorithm="HS256")
    return "test-token-placeholder"


def make_admin_token() -> str:
    """Generate an admin JWT token for testing admin-only endpoints.

    TODO: Include admin role and elevated permissions.
    """
    return make_auth_token(roles=["admin"])


def make_instructor_token() -> str:
    """Generate an instructor JWT token for testing instructor endpoints.

    TODO: Include instructor role.
    """
    return make_auth_token(roles=["instructor"])


# ---------------------------------------------------------------------------
# Data factories
# ---------------------------------------------------------------------------

def make_user_data(**overrides: Any) -> dict:
    """Factory for generating user creation data.

    TODO: Use faker or factory_boy for realistic test data.
    """
    defaults = {
        "email": f"user-{uuid.uuid4().hex[:8]}@example.com",
        "first_name": "Test",
        "last_name": "User",
        "password": "SecureP@ssw0rd!",
        "role": "learner",
    }
    defaults.update(overrides)
    return defaults


def make_course_data(**overrides: Any) -> dict:
    """Factory for generating course creation data.

    TODO: Add default modules and lessons for integration tests.
    """
    defaults = {
        "title": f"Test Course {uuid.uuid4().hex[:6]}",
        "description": "A test course for automated testing.",
        "category": "testing",
        "difficulty_level": "beginner",
    }
    defaults.update(overrides)
    return defaults


def make_assessment_data(**overrides: Any) -> dict:
    """Factory for generating assessment creation data.

    TODO: Add default questions with options.
    """
    defaults = {
        "title": f"Test Quiz {uuid.uuid4().hex[:6]}",
        "assessment_type": "quiz",
        "time_limit_minutes": 30,
        "max_attempts": 2,
        "passing_score": 70.0,
    }
    defaults.update(overrides)
    return defaults
