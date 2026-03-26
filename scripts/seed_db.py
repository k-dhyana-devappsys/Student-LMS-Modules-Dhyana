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


if __name__ == "__main__":
    asyncio.run(main())
