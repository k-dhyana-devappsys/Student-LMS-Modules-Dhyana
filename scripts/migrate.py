"""Production-ready migration runner for LMS project."""

import argparse
import sys
from pathlib import Path
from alembic import command
from alembic.config import Config


def get_alembic_config() -> Config:
    """Read and return Alembic configuration."""
    # Ensure current directory is in PYTHONPATH
    sys.path.append(str(Path.cwd()))
    return Config("alembic.ini")


def run_upgrade(revision: str = "head") -> None:
    """Apply pending migrations."""
    print(f"🚀 Running migration upgrade to {revision}...")
    alembic_cfg = get_alembic_config()
    command.upgrade(alembic_cfg, revision)
    print("✅ Migration upgrade successful!")


def run_downgrade(revision: str = "-1") -> None:
    """Revert migrations."""
    print(f"⏪ Reverting migration to {revision}...")
    alembic_cfg = get_alembic_config()
    command.downgrade(alembic_cfg, revision)
    print("✅ Migration downgrade successful!")


def create_revision(message: str, autogenerate: bool = True, version_path: str = "alembic/versions") -> None:
    """Create a new migration revision."""
    print(f"📝 Creating new migration: {message} in {version_path}...")
    alembic_cfg = get_alembic_config()
    command.revision(
        alembic_cfg, 
        message=message, 
        autogenerate=autogenerate, 
        version_path=version_path
    )


    print("✅ Migration revision created!")



def main() -> None:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="LMS Database Migration Runner")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Upgrade
    up_parser = subparsers.add_parser("upgrade", help="Run migrations")
    up_parser.add_argument("revision", nargs="?", default="head", help="Target revision")

    # Downgrade
    down_parser = subparsers.add_parser("downgrade", help="Revert migrations")
    down_parser.add_argument("revision", nargs="?", default="-1", help="Target revision")

    # Revision
    rev_parser = subparsers.add_parser("revision", help="Create new migration")
    rev_parser.add_argument("message", help="Migration message")
    rev_parser.add_argument("--manual", action="store_true", help="Manual revision (no autogenerate)")
    rev_parser.add_argument("--path", default="alembic/versions", help="Target migration directory")

    # Current

    subparsers.add_parser("current", help="Show current revision")

    # History
    subparsers.add_parser("history", help="Show migration history")

    args = parser.parse_args()

    try:
        if args.command == "upgrade":
            run_upgrade(args.revision)
        elif args.command == "downgrade":
            run_downgrade(args.revision)
        elif args.command == "revision":
            create_revision(args.message, autogenerate=not args.manual, version_path=args.path)
        elif args.command == "current":
            alembic_cfg = get_alembic_config()
            command.current(alembic_cfg)
        elif args.command == "history":
            alembic_cfg = get_alembic_config()
            command.history(alembic_cfg)


    except Exception as e:
        print(f"❌ Error during migration: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
