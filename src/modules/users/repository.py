"""Users repository — data access layer for user-related models.

<<<<<<< HEAD
Extends BaseRepository with user-specific queries: org CRUD, cohort
membership, bulk operations, and skill-based user search.
"""

import uuid
from typing import Any

from sqlalchemy import select, func, delete, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.shared.base_repository import BaseRepository
from src.shared.pagination import paginate_offset
from src.modules.users.models import (
    User,
    Role,
    LearnerProfile,
    Organization,
    Cohort,
    UserCohort,
    BulkImportTask,
)


class UserRepository(BaseRepository[User]):
    """Repository for user-related database operations."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, User)

    # ------------------------------------------------------------------
    # User queries
    # ------------------------------------------------------------------

    async def list_users(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        role: str | None = None,
        organization_id: uuid.UUID | None = None,
        cohort_id: uuid.UUID | None = None,
    ) -> dict:
        """Paginated user listing with optional role, org, and cohort filters."""
        stmt = (
            select(User)
            .where(User.is_deleted.is_(False))
            .options(selectinload(User.roles))
            .order_by(User.created_at.desc())
        )
        if organization_id is not None:
            stmt = stmt.where(User.organization_id == organization_id)
        if cohort_id is not None:
            stmt = stmt.join(User.cohorts).where(Cohort.id == cohort_id)
        if role is not None:
            stmt = stmt.join(User.roles).where(Role.name == role)

        return await paginate_offset(self.session, stmt, page=page, page_size=page_size)

    async def get_user_by_id(self, user_id: uuid.UUID) -> User | None:
        """Fetch a single user with roles pre-loaded."""
        stmt = (
            select(User)
            .options(selectinload(User.roles))
            .where(User.id == user_id, User.is_deleted.is_(False))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_user_by_email(self, email: str) -> User | None:
        """Find user by email (case-insensitive). Used for uniqueness check."""
        stmt = select(User).where(
            func.lower(User.email) == email.lower(),
            User.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_user(self, user_data: dict[str, Any]) -> User:
        """Insert a new User row and return it with roles loaded."""
        user = User(**user_data)
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def create_user_with_profile(
        self, user_data: dict[str, Any], profile_data: dict[str, Any]
    ) -> User:
        """Atomic user + learner profile creation."""
        user = User(**user_data)
        self.session.add(user)
        await self.session.flush()  # Get user.id
        
        profile = LearnerProfile(user_id=user.id, **profile_data)
        self.session.add(profile)
        await self.session.flush()
        
        await self.session.refresh(user)
        return user

    async def assign_role(self, user: User, role_name: str) -> None:
        """Fetch the Role row by name and append it to user.roles."""
        stmt = select(Role).where(Role.name == role_name, Role.is_deleted.is_(False))
        result = await self.session.execute(stmt)
        role = result.scalar_one_or_none()
        if role is None:
            raise ValueError(f"Role '{role_name}' not found")
        user.roles.append(role)
        await self.session.flush()

    async def update_user(self, user: User, updates: dict[str, Any]) -> User:
        """Apply a partial update dict to a User instance and flush."""
        for field, value in updates.items():
            if hasattr(user, field) and value is not None:
                setattr(user, field, value)
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def soft_delete_user(self, user_id: uuid.UUID) -> bool:
        """Soft-delete a user by setting is_deleted=True. Returns False if not found."""
        user = await self.get_user_by_id(user_id)
        if user is None:
            return False
        user.is_deleted = True
        await self.session.flush()
        return True

    async def bulk_create_users(self, users_data: list[dict[str, Any]]) -> list[User]:
        """Batch-insert multiple User rows and flush once."""
        users = [User(**data) for data in users_data]
        self.session.add_all(users)
        await self.session.flush()
        return users

    async def get_user_profile(self, user_id: uuid.UUID) -> LearnerProfile | None:
        """Fetch learner profile by user ID."""
        stmt = select(LearnerProfile).where(LearnerProfile.user_id == user_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    # ------------------------------------------------------------------
    # Cohort queries
    # ------------------------------------------------------------------

    async def get_user_cohorts(self, user_id: uuid.UUID) -> list[Cohort]:
        """Return all cohorts a user belongs to via UserCohort."""
        stmt = (
            select(Cohort)
            .join(UserCohort, UserCohort.cohort_id == Cohort.id)
            .where(
                UserCohort.user_id == user_id,
                Cohort.is_deleted.is_(False),
            )
            .order_by(UserCohort.joined_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def list_cohorts(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        org_id: uuid.UUID | None = None,
    ) -> dict:
        """Paginated cohort listing, optionally scoped to an org."""
        stmt = (
            select(Cohort)
            .where(Cohort.is_deleted.is_(False))
            .order_by(Cohort.created_at.desc())
        )
        if org_id is not None:
            stmt = stmt.where(Cohort.organization_id == org_id)
        return await paginate_offset(self.session, stmt, page=page, page_size=page_size)

    async def get_cohort_by_id(self, cohort_id: uuid.UUID) -> Cohort | None:
        """Fetch a single cohort by UUID."""
        stmt = select(Cohort).where(Cohort.id == cohort_id, Cohort.is_deleted.is_(False))
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_cohort(self, data: dict[str, Any]) -> Cohort:
        """Insert a new Cohort row."""
        cohort = Cohort(**data)
        self.session.add(cohort)
        await self.session.flush()
        await self.session.refresh(cohort)
        return cohort

    async def update_cohort(self, cohort: Cohort, updates: dict[str, Any]) -> Cohort:
        """Apply partial updates to a Cohort and flush."""
        for field, value in updates.items():
            if hasattr(cohort, field):
                setattr(cohort, field, value)
        await self.session.flush()
        await self.session.refresh(cohort)
        return cohort

    async def add_cohort_members(
        self, cohort_id: uuid.UUID, user_ids: list[uuid.UUID], role: str = "member"
    ) -> int:
        """Add users to a cohort, skipping duplicates. Returns count added."""
        added = 0
        for user_id in user_ids:
            existing_stmt = select(UserCohort).where(
                UserCohort.cohort_id == cohort_id,
                UserCohort.user_id == user_id,
            )
            result = await self.session.execute(existing_stmt)
            if result.scalar_one_or_none() is not None:
                continue
            uc = UserCohort(cohort_id=cohort_id, user_id=user_id, role=role)
            self.session.add(uc)
            added += 1
        await self.session.flush()
        return added

    async def remove_cohort_member(self, cohort_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        """Remove a user from a cohort. Returns False if membership not found."""
        stmt = delete(UserCohort).where(
            UserCohort.cohort_id == cohort_id,
            UserCohort.user_id == user_id,
        )
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.rowcount > 0

    async def get_cohort_members(self, cohort_id: uuid.UUID) -> list[User]:
        """Fetch all users belonging to a cohort."""
        stmt = (
            select(User)
            .join(UserCohort, UserCohort.user_id == User.id)
            .options(selectinload(User.roles))
            .where(UserCohort.cohort_id == cohort_id, User.is_deleted.is_(False))
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    # ------------------------------------------------------------------
    # Organization queries
    # ------------------------------------------------------------------

    async def list_organizations(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
    ) -> dict:
        """Paginated list of all organizations."""
        stmt = (
            select(Organization)
            .where(Organization.is_deleted.is_(False))
            .order_by(Organization.name.asc())
        )
        return await paginate_offset(self.session, stmt, page=page, page_size=page_size)

    async def get_organization_by_id(self, org_id: uuid.UUID) -> Organization | None:
        """Fetch a single organization by UUID."""
        stmt = select(Organization).where(
            Organization.id == org_id,
            Organization.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_organization(self, data: dict[str, Any]) -> Organization:
        """Insert a new Organization row."""
        org = Organization(**data)
        self.session.add(org)
        await self.session.flush()
        await self.session.refresh(org)
        return org

    async def update_organization(
        self, org: Organization, updates: dict[str, Any]
    ) -> Organization:
        """Apply partial updates to an Organization and flush."""
        for field, value in updates.items():
            if hasattr(org, field):
                setattr(org, field, value)
        await self.session.flush()
        await self.session.refresh(org)
        return org

    async def get_organization_tree(self, root_id: uuid.UUID | None = None) -> list[dict]:
        """Fetch the full org tree using a recursive CTE.

        Returns a flat list of dicts with id, name, slug, parent_id, depth.
        The service layer converts this into a nested structure.
        """
        anchor_filter = (
            "WHERE parent_id = :root_id AND is_deleted = FALSE"
            if root_id
            else "WHERE parent_id IS NULL AND is_deleted = FALSE"
        )
        cte_sql = text(f"""
            WITH RECURSIVE org_tree AS (
                SELECT id, name, slug, parent_id, description, is_active, 0 AS depth
                FROM organizations
                {anchor_filter}
                UNION ALL
                SELECT o.id, o.name, o.slug, o.parent_id, o.description, o.is_active,
                       ot.depth + 1
                FROM organizations o
                INNER JOIN org_tree ot ON o.parent_id = ot.id
                WHERE o.is_deleted = FALSE
            )
            SELECT * FROM org_tree ORDER BY depth, name
        """)
        params: dict[str, Any] = {"root_id": root_id} if root_id else {}
        result = await self.session.execute(cte_sql, params)
        rows = result.mappings().all()
        return [dict(row) for row in rows]

    # ------------------------------------------------------------------
    # Skill search
    # ------------------------------------------------------------------

    async def search_users_by_skills(
        self,
        skill_slugs: list[str],
        min_mastery: float = 0.5,
        org_id: uuid.UUID | None = None,
        available: bool | None = None,
    ) -> list[dict[str, Any]]:
        """Find users matching specific skills with min mastery level.

        Queries the learner_profiles.preferences JSONB column for a
        'skills' array: [{slug, mastery, available}, ...].
        Returns a list of result dicts ready for SkillSearchResponse.
        """
        skill_conditions = " OR ".join(
            [
                f"""EXISTS (
                    SELECT 1 FROM jsonb_array_elements(lp.preferences->'skills') AS s
                    WHERE s->>'slug' = :{f'slug_{i}'}
                      AND (s->>'mastery')::float >= :min_mastery
                )"""
                for i, _ in enumerate(skill_slugs)
            ]
        )
        base_filter = "u.is_deleted = FALSE AND u.is_active = TRUE"
        if org_id:
            base_filter += " AND u.organization_id = :org_id"
        if available is not None:
            base_filter += " AND lp.preferences->>'available' = :available"

        sql = text(f"""
            SELECT
                u.id          AS user_id,
                u.email,
                u.first_name,
                u.last_name,
                u.org_id      AS organization_id,
                lp.preferences->'skills' AS skills_json
            FROM users u
            LEFT JOIN learner_profiles lp ON lp.user_id = u.id
            WHERE {base_filter}
              AND ({skill_conditions})
        """)

        params: dict[str, Any] = {"min_mastery": min_mastery}
        for i, slug in enumerate(skill_slugs):
            params[f"slug_{i}"] = slug
        if org_id:
            params["org_id"] = org_id
        if available is not None:
            params["available"] = str(available).lower()

        result = await self.session.execute(sql, params)
        rows = result.mappings().all()

        results: list[dict[str, Any]] = []
        for row in rows:
            import json

            raw_skills = row["skills_json"] or []
            if isinstance(raw_skills, str):
                raw_skills = json.loads(raw_skills)

            matched = [
                {"skill": s["slug"], "mastery": float(s.get("mastery", 0))}
                for s in raw_skills
                if s.get("slug") in skill_slugs
                and float(s.get("mastery", 0)) >= min_mastery
            ]
            results.append(
                {
                    "user_id": row["user_id"],
                    "email": row["email"],
                    "first_name": row["first_name"],
                    "last_name": row["last_name"],
                    "organization_id": row["organization_id"],
                    "matched_skills": matched,
                }
            )
        return results


class BulkImportTaskRepository(BaseRepository[BulkImportTask]):
    """Repository for managing asynchronous bulk import task records."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, BulkImportTask)

    async def get_by_task_id(self, task_id: str) -> BulkImportTask | None:
        """Fetch a task record by its unique string-based task_id."""
        stmt = select(BulkImportTask).where(
            BulkImportTask.task_id == task_id,
            BulkImportTask.is_deleted.is_(False),
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
=======
Extends BaseRepository with user-specific queries such as org tree traversal,
cohort membership, and bulk operations.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.base_repository import BaseRepository
from src.modules.users.models import LearnerProfile


class UserRepository(BaseRepository[LearnerProfile]):
    """Repository for user-related database operations.

    TODO: Add methods for org tree queries, cohort management, bulk import.
    """

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, LearnerProfile)

    async def get_by_user_id(self, user_id) -> LearnerProfile | None:
        """Fetch learner profile by user ID.

        TODO: Implement query with eager loading of preferences.
        """
        # TODO: Implement query
        ...

    async def get_organization_tree(self, root_id=None) -> list:
        """Build recursive organization tree from a root node.

        TODO: Use recursive CTE for efficient tree traversal.
        """
        # TODO: Implement recursive CTE query
        ...

    async def get_cohort_members(self, cohort_id) -> list:
        """List all users in a given cohort.

        TODO: Join UserCohort with User, include profiles.
        """
        # TODO: Implement cohort member query
        ...

    async def bulk_create(self, users: list) -> list:
        """Batch insert multiple users.

        TODO: Use bulk_save_objects or COPY for performance.
        """
        # TODO: Implement bulk creation
        ...
>>>>>>> 3c40219 (chore: initial commit)
