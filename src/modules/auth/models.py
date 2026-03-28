"""Auth domain models — SQLAlchemy models for users, roles, permissions, and tokens.

Defines the persistence layer for identity and access management, including
role-based access control and refresh token tracking.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared.base_model import BaseModel


class RefreshToken(BaseModel):
    """Tracks issued refresh tokens for rotation and revocation.
    
    Includes rotation support and revocation tracking.
    """

    __tablename__ = "refresh_tokens"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    token_hash: Mapped[str] = mapped_column(String(512), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    is_revoked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    device_info: Mapped[str | None] = mapped_column(Text, nullable=True)

    user: Mapped["User"] = relationship("src.modules.users.models.User", back_populates="refresh_tokens")

