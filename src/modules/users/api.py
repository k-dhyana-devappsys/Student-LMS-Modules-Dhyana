"""Users API endpoints — user CRUD, bulk import, organizations, cohorts, and skill search."""

import uuid

from fastapi import APIRouter, Depends, Query, UploadFile, File, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.dependencies import get_db, get_current_user          # ← shared deps
from src.modules.users.models import User                       # ← users domain
from src.modules.users.repository import UserRepository, BulkImportTaskRepository
from src.modules.users.schemas import (
    BulkImportErrorDetail,
    BulkImportStatus,
    BulkImportTask,
    CohortCreateRequest,
    CohortMemberRequest,
    CohortSchema,
    CohortUpdateRequest,
    OrgTreeNode,
    OrgTreeResponse,
    OrganizationCreateRequest,
    OrganizationSchema,
    OrganizationUpdateRequest,
    PaginatedCohortsResponse,
    PaginatedOrgsResponse,
    PaginatedUsersResponse,
    SkillSearchResponse,
    UserCohortsResponse,
    UserCreateRequest,
    UserProfile,
    UserSkillMatch,
    UserUpdateRequest,
)
from src.modules.users.service import UserService

router = APIRouter(prefix="/users", tags=["users"])


def get_user_service(db: AsyncSession = Depends(get_db)) -> UserService:
    return UserService(UserRepository(db), BulkImportTaskRepository(db))


@router.get("", response_model=PaginatedUsersResponse)
async def list_users(
    page: int = Query(1, ge=1, description="Page number, 1-indexed"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    role: str | None = Query(None, description="Filter by role name e.g. learner, admin"),
    org_id: uuid.UUID | None = Query(None, description="Filter by organization UUID"),
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> PaginatedUsersResponse:
    """List users with pagination and optional role / org filtering."""
    result = await service.list_users(
        page=page, page_size=page_size, role=role, org_id=org_id
    )
    return PaginatedUsersResponse(
        items=[UserProfile.from_user(u) for u in result["items"]],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        total_pages=result["total_pages"],
    )


@router.post("", response_model=UserProfile, status_code=status.HTTP_201_CREATED)
async def create_user(
    data: UserCreateRequest,
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> UserProfile:
    """Create a new user account."""
    user = await service.create_user(data.model_dump())
    return UserProfile.from_user(user)


@router.post(
    "/bulk-import",
    response_model=BulkImportTask,
    status_code=status.HTTP_202_ACCEPTED,
)
async def bulk_import_users(
    file: UploadFile = File(..., description="CSV: email, first_name, last_name, role, cohort"),
    send_invites: bool = Query(True, description="Send invitation emails to new users"),
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> BulkImportTask:
    """Start a bulk user import from a CSV file (async)."""
    if not file.filename or not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only CSV files are accepted.",
        )
    contents = await file.read()
    task = await service.bulk_import_start(contents, _current_user.id, send_invites=send_invites)
    return BulkImportTask(
        task_id=task.task_id,
        total_rows=task.total_records,
        status=task.status,
    )


@router.get("/bulk-import/{task_id}", response_model=BulkImportStatus)
async def get_bulk_import_status(
    task_id: uuid.UUID,
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> BulkImportStatus:
    """Poll the status of a bulk-import job."""
    task = await service.get_bulk_import_status(task_id)

    # Map persistent results back to the status schema
    results = task.results or {}
    return BulkImportStatus(
        task_id=task.task_id,
        status=task.status,
        total_rows=task.total_records,
        created=task.processed_records,
        failed=task.failed_records,
        skipped=results.get("skipped", 0),
        errors=[BulkImportErrorDetail(**e) for e in results.get("errors", [])]
    )


@router.get("/organizations", response_model=PaginatedOrgsResponse)
async def list_organizations(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> PaginatedOrgsResponse:
    """List all organizations."""
    result = await service.list_organizations(page=page, page_size=page_size)
    return PaginatedOrgsResponse(
        items=[OrganizationSchema.from_org(o) for o in result["items"]],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        total_pages=result["total_pages"],
    )


@router.post(
    "/organizations",
    response_model=OrganizationSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_organization(
    data: OrganizationCreateRequest,
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> OrganizationSchema:
    """Create a new organization."""
    org = await service.create_organization(data.model_dump())
    return OrganizationSchema.from_org(org)


@router.get("/organizations/tree", response_model=OrgTreeResponse)
async def get_organization_tree(
    root_id: uuid.UUID | None = Query(None, description="Start tree from this org UUID"),
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> OrgTreeResponse:
    """Return the hierarchical organization tree."""
    tree = await service.get_organization_tree(root_id)
    roots = [OrgTreeNode(**node) for node in tree]
    return OrgTreeResponse(roots=roots)


@router.get("/organizations/{org_id}", response_model=OrganizationSchema)
async def get_organization(
    org_id: uuid.UUID,
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> OrganizationSchema:
    """Get details of a single organization."""
    org = await service.get_organization(org_id)
    return OrganizationSchema.from_org(org)


@router.patch("/organizations/{org_id}", response_model=OrganizationSchema)
async def update_organization(
    org_id: uuid.UUID,
    data: OrganizationUpdateRequest,
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> OrganizationSchema:
    """Partially update an organization."""
    org = await service.update_organization(org_id, data.model_dump(exclude_none=True))
    return OrganizationSchema.from_org(org)


@router.get("/organizations/{org_id}/tree", response_model=OrgTreeResponse)
async def get_organization_subtree(
    org_id: uuid.UUID,
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> OrgTreeResponse:
    """Return the hierarchical subtree for an org."""
    tree = await service.get_organization_tree(org_id)
    roots = [OrgTreeNode(**node) for node in tree]
    return OrgTreeResponse(roots=roots)


@router.get("/cohorts", response_model=PaginatedCohortsResponse)
async def list_cohorts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    org_id: uuid.UUID | None = Query(None, description="Filter by organization"),
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> PaginatedCohortsResponse:
    """List cohorts."""
    result = await service.list_cohorts(page=page, page_size=page_size, org_id=org_id)
    return PaginatedCohortsResponse(
        items=[CohortSchema.from_cohort(c) for c in result["items"]],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        total_pages=result["total_pages"],
    )


@router.post(
    "/cohorts",
    response_model=CohortSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_cohort(
    data: CohortCreateRequest,
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> CohortSchema:
    """Create a new cohort."""
    cohort = await service.create_cohort(data.model_dump())
    return CohortSchema.from_cohort(cohort)


@router.get("/cohorts/{cohort_id}", response_model=CohortSchema)
async def get_cohort(
    cohort_id: uuid.UUID,
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> CohortSchema:
    """Get single cohort details."""
    cohort = await service.get_cohort(cohort_id)
    return CohortSchema.from_cohort(cohort)


@router.patch("/cohorts/{cohort_id}", response_model=CohortSchema)
async def update_cohort(
    cohort_id: uuid.UUID,
    data: CohortUpdateRequest,
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> CohortSchema:
    """Update a cohort."""
    cohort = await service.update_cohort(cohort_id, data.model_dump(exclude_none=True))
    return CohortSchema.from_cohort(cohort)


@router.post("/cohorts/{cohort_id}/members", status_code=status.HTTP_200_OK)
async def add_cohort_members(
    cohort_id: uuid.UUID,
    data: CohortMemberRequest,
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> dict:
    """Add users to a cohort."""
    added = await service.add_cohort_members(cohort_id, data.user_ids, data.role)
    return {"added": added, "cohort_id": str(cohort_id)}


@router.delete(
    "/cohorts/{cohort_id}/members/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def remove_cohort_member(
    cohort_id: uuid.UUID,
    user_id: uuid.UUID,
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> None:
    """Remove user from cohort."""
    await service.remove_cohort_member(cohort_id, user_id)


@router.get("/search-by-skills", response_model=SkillSearchResponse)
async def search_by_skills(
    skills: str = Query(..., description="Comma-separated skill slugs"),
    min_mastery: float = Query(0.5, ge=0.0, le=1.0),
    org_id: uuid.UUID | None = Query(None),
    available: bool | None = Query(None),
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> SkillSearchResponse:
    """Find users with specific skill sets."""
    skill_slugs = [s.strip() for s in skills.split(",") if s.strip()]
    if not skill_slugs:
        raise HTTPException(status_code=400, detail="Skills required.")
    results = await service.search_by_skills(
        skill_slugs=skill_slugs,
        min_mastery=min_mastery,
        org_id=org_id,
        available=available,
    )
    return SkillSearchResponse(
        total=len(results),
        users=[UserSkillMatch(**r) for r in results],
    )


@router.get("/{user_id}", response_model=UserProfile)
async def get_user(
    user_id: uuid.UUID,
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> UserProfile:
    """Retrieve a single user profile."""
    user = await service.get_user(user_id)
    return UserProfile.from_user(user)


@router.patch("/{user_id}", response_model=UserProfile)
async def update_user(
    user_id: uuid.UUID,
    data: UserUpdateRequest,
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> UserProfile:
    """Partial-update a user profile."""
    user = await service.update_user(user_id, data.model_dump(exclude_none=True))
    return UserProfile.from_user(user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: uuid.UUID,
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> None:
    """Soft-delete a user account."""
    await service.delete_user(user_id)


@router.get("/{user_id}/cohorts", response_model=UserCohortsResponse)
async def get_user_cohorts(
    user_id: uuid.UUID,
    service: UserService = Depends(get_user_service),
    _current_user: User = Depends(get_current_user),
) -> UserCohortsResponse:
    """List all cohorts the user is a member of."""
    cohorts = await service.get_user_cohorts(user_id)
    return UserCohortsResponse(
        user_id=user_id,
        cohorts=[CohortSchema.from_cohort(c) for c in cohorts],
    )