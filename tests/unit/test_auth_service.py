from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException

from src.modules.auth.service import AuthService
from src.modules.users.models import UserRole
from src.shared.utils.security import hash_password


@pytest.mark.unit
@pytest.mark.asyncio
async def test_authenticate_uses_rbac_roles_for_admin_portal_access() -> None:
    repository = AsyncMock()
    repository.get_user_by_email.return_value = SimpleNamespace(
        id="user-1",
        email="admin@lms.com",
        hashed_password=hash_password("admin123"),
        is_active=True,
        mfa_enabled=False,
        role=UserRole.learner,
        roles=[SimpleNamespace(name="super_admin")],
    )
    service = AuthService(repository)
    service._generate_token_pair = AsyncMock(
        return_value={"access_token": "a", "refresh_token": "r", "token_type": "bearer"}
    )

    tokens = await service.authenticate("admin@lms.com", "admin123", "admin")

    assert tokens["access_token"] == "a"


@pytest.mark.unit
@pytest.mark.asyncio
async def test_authenticate_blocks_pure_learner_from_admin_portal() -> None:
    repository = AsyncMock()
    repository.get_user_by_email.return_value = SimpleNamespace(
        id="user-2",
        email="learner1@lms.com",
        hashed_password=hash_password("password123"),
        is_active=True,
        mfa_enabled=False,
        role=UserRole.learner,
        roles=[SimpleNamespace(name="learner")],
    )
    service = AuthService(repository)

    with pytest.raises(HTTPException) as exc_info:
        await service.authenticate("learner1@lms.com", "password123", "admin")

    assert exc_info.value.status_code == 403
    assert exc_info.value.detail == "Students can only login from student portal"
