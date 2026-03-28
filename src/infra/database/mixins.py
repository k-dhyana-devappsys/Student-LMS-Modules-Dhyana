"""SQLAlchemy model mixins for cross-cutting concerns."""

import uuid
<<<<<<< HEAD
from datetime import datetime

from sqlalchemy import String,ForeignKey,DateTime,func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.schema import FetchedValue
=======

from sqlalchemy import String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
>>>>>>> 3c40219 (chore: initial commit)


class TenantMixin:
    """Adds org_id for multi-tenant row-level scoping."""

<<<<<<< HEAD
    org_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey("organizations.id" , ondelete='CASCADE'), #need to add a foreign key 
        index=True, 
        nullable=False
    )
=======
    org_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), index=True, nullable=False)

>>>>>>> 3c40219 (chore: initial commit)

class SlugMixin:
    """Adds a URL-friendly slug column."""

<<<<<<< HEAD
    slug: Mapped[str] = mapped_column(
        String(255), 
        unique=True, 
        index=True, 
        nullable=False
        )


class TimestampMixin:
    """Adds created_at and updated_at timestamps."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )



=======
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
>>>>>>> 3c40219 (chore: initial commit)
