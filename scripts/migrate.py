"""Database migration runner — wrapper around Alembic for LMS migrations.

Provides a convenient CLI for running database migrations with proper
configuration and environment handling.

Usage:
    python -m scripts.migrate upgrade head       # Apply all pending migrations
    python -m scripts.migrate downgrade -1       # Revert last migration
    python -m scripts.migrate revision "message" # Create new migration
    python -m scripts.migrate current            # Show current revision
    python -m scripts.migrate history            # Show migration history

TODO: Integrate with Alembic programmatic API.
TODO: Add pre-migration backup support for production.
TODO: Add migration validation (check for destructive operations).
"""

import sys
import argparse
from alembic.config import Config
from alembic import command


def get_alembic_config() -> Config:
    """Read and return Alembic configuration."""
    return Config("alembic.ini")


def run_upgrade(revision: str = "head") -> None:
    """Apply pending migrations up to the specified revision."""
    print(f"Upgrading database to revision: {revision}")
    alembic_cfg = get_alembic_config()
    command.upgrade(alembic_cfg, revision)


def run_downgrade(revision: str = "-1") -> None:
    """Revert migrations to the specified revision."""
    print(f"Downgrading database to revision: {revision}")
    alembic_cfg = get_alembic_config()
    command.downgrade(alembic_cfg, revision)


def create_revision(message: str, module: str = None) -> None:
    """Create a new migration revision with auto-detection."""
    print(f"Creating migration: {message}")
    alembic_cfg = get_alembic_config()
    
    if module:
        # Override version_locations for this revision
        # This ensures the new file is created in the module's migration folder
        module_path = f"src/modules/{module}/migrations/versions"
        base_path = "src/migrations/versions"
        alembic_cfg.set_main_option("version_locations", f"{module_path} {base_path}")
        print(f"Targeting module: {module} ({module_path})")

    command.revision(alembic_cfg, message=message, autogenerate=True)


def show_current() -> None:
    """Show the current migration revision."""
    print("Current migration revision:")
    alembic_cfg = get_alembic_config()
    command.current(alembic_cfg)


def show_history() -> None:
    """Show the migration history."""
    print("Migration history:")
    alembic_cfg = get_alembic_config()
    command.history(alembic_cfg)


def main() -> None:
    """Parse CLI arguments and run the appropriate migration command."""
    parser = argparse.ArgumentParser(description="Database migration runner for LMS.")
    subparsers = parser.add_subparsers(dest="command", help="Migration commands")

    # Upgrade
    upgrade_parser = subparsers.add_parser("upgrade", help="Apply pending migrations")
    upgrade_parser.add_argument("revision", nargs="?", default="head", help="Target revision (default: head)")

    # Downgrade
    downgrade_parser = subparsers.add_parser("downgrade", help="Revert migrations")
    downgrade_parser.add_argument("revision", nargs="?", default="-1", help="Target revision (default: -1)")

    # Revision
    revision_parser = subparsers.add_parser("revision", help="Create new migration revision")
    revision_parser.add_argument("message", help="Migration description")
    revision_parser.add_argument("--module", help="Target module for the migration (e.g., users, auth)")

    # Current
    subparsers.add_parser("current", help="Show current revision")

    # History
    subparsers.add_parser("history", help="Show migration history")

    args = parser.parse_args()

    if args.command == "upgrade":
        run_upgrade(args.revision)
    elif args.command == "downgrade":
        run_downgrade(args.revision)
    elif args.command == "revision":
        create_revision(args.message, args.module)
    elif args.command == "current":
        show_current()
    elif args.command == "history":
        show_history()
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
