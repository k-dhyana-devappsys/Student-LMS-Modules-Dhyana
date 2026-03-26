import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, Table, Column
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared.base_model import BaseModel

from src.modules.users.models import (  # noqa: F401
    User, Role, Permission, RefreshToken,
    user_roles, role_permissions,
)

# Association tables and models are imported from src.modules.users.models
# to avoid MetaData conflicts and maintain a single source of truth.