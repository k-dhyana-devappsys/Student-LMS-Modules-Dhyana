"""Users service — business logic for user lifecycle, cohorts, and organization management.

Orchestrates user CRUD, bulk imports, cohort assignments, organization
CRUD and tree operations, and skill-based user search.

Bulk import uses an in-process task store so the upload endpoint can return
HTTP 202 immediately while processing continues in the background.
"""

import csv
import io
import secrets
import string
import uuid
from typing import Any

from fastapi import HTTPException, status

from src.shared.base_service import BaseService
from src.shared.utils.security import hash_password
from src.modules.users.repository import UserRepository, BulkImportTaskRepository
from src.modules.users.schemas import BulkImportResult, BulkImportStatus


def _generate_password(length: int = 16) -> str:
    """Generate a cryptographically secure random password."""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()"
    return "".join(secrets.choice(alphabet) for _ in range(length))


class UserService(BaseService):
    """Service layer for user management operations."""

    def __init__(self, repository: UserRepository, task_repository: BulkImportTaskRepository) -> None:
        super().__init__()
        self.repository = repository
        self.task_repository = task_repository


    async def list_users(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        role: str | None = None,
        org_id: uuid.UUID | None = None,
    ) -> dict:
        """Return a paginated, filtered list of users."""
        self.logger.info("list_users", page=page, page_size=page_size, role=role, org_id=org_id)
        return await self.repository.list_users(
            page=page, page_size=page_size, role=role, org_id=org_id
        )

    async def create_user(self, data: dict[str, Any]):
        """Create a new user, assign role, optionally assign cohorts.

        - If password is omitted a random one is generated (invite e-mail should
          be sent downstream via event/task — marked TODO).
        - Raises 409 if the email is already registered.
        - Raises 400 if the requested role does not exist.
        """
        self.logger.info("create_user", email=data["email"])

        existing = await self.repository.get_user_by_email(data["email"])
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email already exists.",
            )

        role_name = data.pop("role", "learner")
        raw_password = data.pop("password", None) or _generate_password()
        org_id = data.pop("org_id", None)
        cohort_ids: list[uuid.UUID] = data.pop("cohort_ids", [])

        user_data: dict[str, Any] = {
            **data,
            "hashed_password": hash_password(raw_password),
            "org_id": org_id,
        }

        try:
            user = await self.repository.create_user(user_data)
            await self.repository.assign_role(user, role_name)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

        # Assign to requested cohorts (non-fatal if cohort not found)
        if cohort_ids:
            for cid in cohort_ids:
                try:
                    await self.repository.add_cohort_members(cid, [user.id])
                except Exception:
                    self.logger.warning("cohort_assignment_failed", cohort_id=cid, user_id=user.id)

        self.logger.info("user_created", user_id=user.id)
        return user

    async def get_user(self, user_id: uuid.UUID):
        """Fetch a single user by ID. Raises 404 if not found."""
        user = await self.repository.get_user_by_id(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        return user

    async def update_user(self, user_id: uuid.UUID, data: dict[str, Any]):
        """Partial-update a user profile.

        Handles top-level fields (first_name, last_name, is_active) as well
        as nested profile and learner_preferences dicts.
        """
        user = await self.get_user(user_id)

        updates: dict[str, Any] = {}
        for field in ("first_name", "last_name", "is_active"):
            if data.get(field) is not None:
                updates[field] = data[field]

        self.logger.info("update_user", user_id=user_id, fields=list(updates))
        user = await self.repository.update_user(user, updates)

        # Update learner profile fields if provided
        profile_data = data.get("profile") or {}
        prefs_data = data.get("learner_preferences") or {}
        if profile_data or prefs_data:
            lp = await self.repository.get_by_user_id(user.id)
            if lp is not None:
                lp_updates: dict[str, Any] = {}
                for field in ("bio", "avatar_url", "timezone", "language"):
                    if field in profile_data:
                        lp_updates[field] = profile_data[field]
                if prefs_data:
                    existing_prefs = lp.preferences or {}
                    lp_updates["preferences"] = {**existing_prefs, **prefs_data}
                if lp_updates:
                    await self.repository.update_user(lp, lp_updates)  # type: ignore[arg-type]

        return user

    async def delete_user(self, user_id: uuid.UUID) -> None:
        """Soft-delete a user. Raises 404 if not found."""
        deleted = await self.repository.soft_delete_user(user_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
        self.logger.info("user_deleted", user_id=user_id)



    async def bulk_import_start(
        self, file_contents: bytes, created_by: uuid.UUID, send_invites: bool = True
    ) -> Any:
        """Parse the CSV, count rows, create a DB task record, and return it."""
        self.logger.info("bulk_import_started")

        try:
            text_body = file_contents.decode("utf-8-sig")
            reader = list(csv.DictReader(io.StringIO(text_body)))
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Could not parse CSV: {exc}",
            )

        task_uuid = str(uuid.uuid4())
        total_rows = len(reader)

        task_record = await self.task_repository.create({
            "task_id": task_uuid,
            "status": "processing",
            "total_records": total_rows,
            "created_by": created_by
        })

        # Process synchronously (replace with Celery delay in production)
        await self._process_bulk_import(task_uuid, reader, send_invites)

        # Refresh for latest status after processing
        return await self.task_repository.get_by_task_id(task_uuid)

    async def _process_bulk_import(
        self,
        task_id: str,
        rows: list[dict],
        send_invites: bool,
    ) -> None:
        """Internal: process CSV rows and update the task status in DB."""
        task = await self.task_repository.get_by_task_id(task_id)
        if not task:
            return

        required_fields = {"email", "first_name", "last_name"}
        valid_rows: list[dict[str, Any]] = []
        seen_emails: set[str] = set()
        errors: list[dict] = []
        skipped = 0

        for i, row in enumerate(rows, start=2):
            missing = required_fields - {k for k, v in row.items() if v and v.strip()}
            if missing:
                errors.append({
                    "row": i,
                    "email": row.get("email", ""),
                    "error": f"Missing fields: {sorted(missing)}",
                })
                skipped += 1
                continue

            email = row["email"].strip().lower()
            if email in seen_emails:
                errors.append({"row": i, "email": email, "error": "Duplicate email in file"})
                skipped += 1
                continue

            existing = await self.repository.get_user_by_email(email)
            if existing:
                errors.append({"row": i, "email": email, "error": "Duplicate email"})
                skipped += 1
                continue

            seen_emails.add(email)
            raw_password = (row.get("password") or "").strip() or _generate_password()
            valid_rows.append({
                "email": email,
                "first_name": row["first_name"].strip(),
                "last_name": row["last_name"].strip(),
                "hashed_password": hash_password(raw_password),
                "org_id": None,
                "_role": (row.get("role") or "learner").strip() or "learner",
                "_cohort": (row.get("cohort") or "").strip(),
            })

        created_count = 0
        failed_count = 0
        if valid_rows:
            role_col = [r.pop("_role") for r in valid_rows]
            _cohort_col = [r.pop("_cohort") for r in valid_rows]
            try:
                users = await self.repository.bulk_create_users(valid_rows)
                for user, role_name in zip(users, role_col):
                    try:
                        await self.repository.assign_role(user, role_name)
                    except ValueError:
                        errors.append({
                            "row": 0,
                            "email": user.email,
                            "error": f"Role '{role_name}' not found",
                        })
                created_count = len(users)
            except Exception as exc:
                failed_count = len(valid_rows)
                self.logger.error("bulk_import_db_error", error=str(exc))

        # Update persistent task record
        await self.task_repository.update(task.id, {
            "status": "completed",
            "processed_records": created_count,
            "failed_records": failed_count + (len(errors) - skipped),
            "results": {
                "created": created_count,
                "failed": failed_count,
                "skipped": skipped,
                "errors": errors
            }
        })
        self.logger.info("bulk_import_done", task_id=task_id, created=created_count)

    async def get_bulk_import_status(self, task_id: uuid.UUID) -> Any:
        """Retrieve the status of a bulk-import task from DB."""
        task = await self.task_repository.get_by_task_id(str(task_id))
        if task is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found.",
            )
        return task


    async def list_organizations(self, *, page: int = 1, page_size: int = 20) -> dict:
        """Return paginated list of organizations."""
        return await self.repository.list_organizations(page=page, page_size=page_size)

    async def create_organization(self, data: dict[str, Any]):
        """Create and persist a new organization."""
        # Map parent_org_id → parent_id (model column name)
        org_data: dict[str, Any] = {
            "name": data["name"],
            "slug": data["slug"],
            "parent_id": data.get("parent_org_id"),
            "description": data.get("description"),
            "is_active": True,
        }
        self.logger.info("create_organization", slug=data["slug"])
        return await self.repository.create_organization(org_data)

    async def get_organization(self, org_id: uuid.UUID):
        """Get a single organization by ID. Raises 404 if not found."""
        org = await self.repository.get_organization_by_id(org_id)
        if org is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Organization not found.",
            )
        return org

    async def update_organization(self, org_id: uuid.UUID, data: dict[str, Any]):
        """Partially update an organization."""
        org = await self.get_organization(org_id)
        updates: dict[str, Any] = {}
        field_map = {
            "name": "name",
            "slug": "slug",
            "parent_org_id": "parent_id",
            "description": "description",
            "is_active": "is_active",
        }
        for src, dst in field_map.items():
            if data.get(src) is not None:
                updates[dst] = data[src]
        self.logger.info("update_organization", org_id=org_id, fields=list(updates))
        return await self.repository.update_organization(org, updates)

    async def get_organization_tree(self, root_id: uuid.UUID | None = None) -> list[dict]:
        """Return the org hierarchy as a nested tree."""
        flat = await self.repository.get_organization_tree(root_id)
        return self._build_tree(flat)

    @staticmethod
    def _build_tree(flat: list[dict]) -> list[dict]:
        """Convert a flat parent_id list into a nested children tree."""
        index: dict[uuid.UUID, dict] = {}
        roots: list[dict] = []

        for node in flat:
            node_copy = {**node, "children": []}
            node_id = node_copy["id"]
            index[node_id] = node_copy

        for node in index.values():
            parent_id = node.get("parent_id")
            if parent_id and parent_id in index:
                index[parent_id]["children"].append(node)
            else:
                roots.append(node)

        return roots


    async def list_cohorts(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        org_id: uuid.UUID | None = None,
    ) -> dict:
        """Return paginated cohort listing."""
        return await self.repository.list_cohorts(page=page, page_size=page_size, org_id=org_id)

    async def create_cohort(self, data: dict[str, Any]):
        """Create a new cohort."""
        cohort_data: dict[str, Any] = {
            "name": data["name"],
            "description": data.get("description"),
            "organization_id": data.get("org_id"),
            "max_capacity": data.get("max_capacity"),
            "start_date": data.get("start_date"),
            "end_date": data.get("end_date"),
        }
        self.logger.info("create_cohort", name=data["name"])
        return await self.repository.create_cohort(cohort_data)

    async def get_cohort(self, cohort_id: uuid.UUID):
        """Get a cohort by ID. Raises 404 if not found."""
        cohort = await self.repository.get_cohort_by_id(cohort_id)
        if cohort is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cohort not found.",
            )
        return cohort

    async def update_cohort(self, cohort_id: uuid.UUID, data: dict[str, Any]):
        """Partially update a cohort."""
        cohort = await self.get_cohort(cohort_id)
        field_map = {
            "name": "name",
            "description": "description",
            "org_id": "organization_id",
            "max_capacity": "max_capacity",
            "start_date": "start_date",
            "end_date": "end_date",
            "is_active": "is_active",
        }
        updates = {dst: data[src] for src, dst in field_map.items() if data.get(src) is not None}
        self.logger.info("update_cohort", cohort_id=cohort_id, fields=list(updates))
        return await self.repository.update_cohort(cohort, updates)

    async def add_cohort_members(
        self, cohort_id: uuid.UUID, user_ids: list[uuid.UUID], role: str = "member"
    ) -> int:
        """Add users to a cohort (skips duplicates)."""
        await self.get_cohort(cohort_id)  # validates existence
        added = await self.repository.add_cohort_members(cohort_id, user_ids, role)
        self.logger.info("cohort_members_added", cohort_id=cohort_id, added=added)
        return added

    async def remove_cohort_member(self, cohort_id: uuid.UUID, user_id: uuid.UUID) -> None:
        """Remove a user from a cohort. Raises 404 if membership not found."""
        await self.get_cohort(cohort_id)
        removed = await self.repository.remove_cohort_member(cohort_id, user_id)
        if not removed:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cohort membership not found.",
            )
        self.logger.info("cohort_member_removed", cohort_id=cohort_id, user_id=user_id)

    async def get_user_cohorts(self, user_id: uuid.UUID) -> list:
        """List all cohorts for a user. Raises 404 if user doesn't exist."""
        await self.get_user(user_id)
        return await self.repository.get_user_cohorts(user_id)


    async def search_by_skills(
        self,
        skill_slugs: list[str],
        min_mastery: float = 0.5,
        org_id: uuid.UUID | None = None,
        available: bool | None = None,
    ) -> list[dict[str, Any]]:
        """Find users matching the requested skill set."""
        self.logger.info(
            "search_by_skills", skills=skill_slugs, min_mastery=min_mastery, org_id=org_id
        )
        return await self.repository.search_users_by_skills(
            skill_slugs=skill_slugs,
            min_mastery=min_mastery,
            org_id=org_id,
            available=available,
        )