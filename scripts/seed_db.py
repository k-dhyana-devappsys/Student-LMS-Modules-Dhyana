<<<<<<< HEAD
import asyncio
import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy import select
from src.infra.database.session import async_session_factory
from src.modules.auth.models import RefreshToken
from src.modules.users.models import User, UserRole, Role, Organization, Permission, LearnerProfile, Cohort
from src.shared.utils.security import hash_password

async def seed_roles_and_permissions(session) -> dict[str, Role]:
    print("Seeding roles and permissions...")
    roles_data = [
        {"name": "super_admin", "description": "System-wide administrator"},
        {"name": "org_admin", "description": "Organization administrator"},
        {"name": "instructor", "description": "Course instructor"},
        {"name": "learner", "description": "Student/Learner"},
    ]
    
    roles = {}
    for r_data in roles_data:
        stmt = select(Role).where(Role.name == r_data["name"])
        result = await session.execute(stmt)
        role = result.scalar_one_or_none()
        if not role:
            role = Role(**r_data)
            session.add(role)
            await session.flush()
        roles[r_data["name"]] = role
    
    return roles

async def seed_organizations(session) -> Organization:
    print("Seeding organization...")
    stmt = select(Organization).where(Organization.slug == "acme-corp")
    result = await session.execute(stmt)
    org = result.scalar_one_or_none()
    if not org:
        org = Organization(
            name="Acme Corp",
            slug="acme-corp",
            description="Default demo organization",
            settings_json={"theme": "dark", "features": ["gamification", "labs"]},
            logo_url="https://placehold.co/200x200?text=Acme+Corp"
        )
        session.add(org)
        await session.flush()
    return org

async def seed_users(session, roles, org) -> list[User]:
    print("Seeding users...")
    users = []
    
    # Super Admin
    admin_data = {
        "email": "admin@lms.com",
        "first_name": "System",
        "last_name": "Admin",
        "role": UserRole.super_admin,
        "hashed_password": hash_password("admin123"),
        "organization_id": org.id
    }
    stmt = select(User).where(User.email == admin_data["email"])
    result = await session.execute(stmt)
    admin = result.scalar_one_or_none()
    if not admin:
        admin = User(**admin_data)
        admin.roles.append(roles["super_admin"])
        session.add(admin)
        await session.flush()
        profile = LearnerProfile(user_id=admin.id, bio="System Administrator")
        session.add(profile)
    users.append(admin)

    # 5 Instructors
    for i in range(1, 6):
        email = f"instructor{i}@lms.com"
        stmt = select(User).where(User.email == email)
        result = await session.execute(stmt)
        instr = result.scalar_one_or_none()
        if not instr:
            instr = User(
                email=email,
                first_name=f"Instructor",
                last_name=str(i),
                role=UserRole.instructor,
                hashed_password=hash_password("password123"),
                organization_id=org.id
            )
            instr.roles.append(roles["instructor"])
            session.add(instr)
            await session.flush()
            profile = LearnerProfile(user_id=instr.id, bio=f"Expert Instructor {i}")
            session.add(profile)
        users.append(instr)

    # 50 Learners
    for i in range(1, 51):
        email = f"learner{i}@lms.com"
        stmt = select(User).where(User.email == email)
        result = await session.execute(stmt)
        learner = result.scalar_one_or_none()
        if not learner:
            learner = User(
                email=email,
                first_name=f"Student",
                last_name=str(i),
                role=UserRole.learner,
                hashed_password=hash_password("password123"),
                organization_id=org.id
            )
            learner.roles.append(roles["learner"])
            session.add(learner)
            await session.flush()
            profile = LearnerProfile(user_id=learner.id, bio=f"Student record {i}")
            session.add(profile)
        users.append(learner)
    
    return users

async def seed_cohorts(session, org, instructors) -> None:
    print("Seeding cohorts...")
    for i in range(1, 4):
        name = f"Cohort {i}"
        stmt = select(Cohort).where(Cohort.name == name)
        result = await session.execute(stmt)
        if not result.scalar_one_or_none():
            cohort = Cohort(
                name=name,
                description=f"Standard training cohort {i}",
                organization_id=org.id,
                instructor_id=instructors[i-1].id if i <= len(instructors) else instructors[0].id,
                is_active=True
            )
            session.add(cohort)
    await session.flush()

async def main() -> None:
    print("Seeding database...")
    async with async_session_factory() as session:
        try:
            roles = await seed_roles_and_permissions(session)
            org = await seed_organizations(session)
            users = await seed_users(session, roles, org)
            instructors = [u for u in users if u.role == UserRole.instructor]
            await seed_cohorts(session, org, instructors)
            await session.commit()
            print("Database seeding complete.")
        except Exception as e:
            import traceback
            err_msg = traceback.format_exc()
            print(f"Error seeding database: {e}")
            with open("seed_error.full.log", "w", encoding="utf-8") as f:
                f.write(err_msg)
            await session.rollback()
=======
"""Seed database with initial data for development and testing.

Populates the database with:
- Default roles and permissions (admin, instructor, learner)
- Sample organizations and cohorts
- Demo users with various roles
- Sample courses with modules and lessons
- Badge and achievement definitions
- Subscription plans

Usage:
    python -m scripts.seed_db [--env dev|staging] [--reset]

TODO: Implement seeding logic using SQLAlchemy async session.
TODO: Add --reset flag to truncate tables before seeding.
TODO: Add --env flag to seed different data per environment.
"""

import asyncio
import sys


async def seed_roles_and_permissions() -> None:
    """Seed default roles (admin, instructor, learner, org_admin) and permissions.

    TODO: Create role records with associated permissions.
    """
    # TODO: Implement role and permission seeding
    ...


async def seed_organizations() -> None:
    """Seed sample organizations with hierarchy.

    TODO: Create parent and child organizations for testing org tree.
    """
    # TODO: Implement organization seeding
    ...


async def seed_users() -> None:
    """Seed demo users with various roles.

    TODO: Create admin, instructor, and learner users with hashed passwords.
    """
    # TODO: Implement user seeding
    ...


async def seed_courses() -> None:
    """Seed sample courses with modules, lessons, and content.

    TODO: Create courses in various states (draft, published) with full content.
    """
    # TODO: Implement course seeding
    ...


async def seed_badges_and_achievements() -> None:
    """Seed badge and achievement definitions.

    TODO: Create badge definitions with criteria for common milestones.
    """
    # TODO: Implement badge and achievement seeding
    ...


async def seed_plans() -> None:
    """Seed subscription plans for billing.

    TODO: Create free, starter, pro, and enterprise plans.
    """
    # TODO: Implement plan seeding
    ...


async def main() -> None:
    """Run all seeding functions in order.

    TODO: Parse CLI arguments, establish database connection, run seeders.
    """
    print("Seeding database...")
    # TODO: Establish async database connection
    # TODO: Run seeders in dependency order
    await seed_roles_and_permissions()
    await seed_organizations()
    await seed_users()
    await seed_courses()
    await seed_badges_and_achievements()
    await seed_plans()
    print("Database seeding complete.")

>>>>>>> 3c40219 (chore: initial commit)

if __name__ == "__main__":
    asyncio.run(main())
