"""Event handler registry — maps event types to handler coroutines."""

from src.shared.events.bus import event_bus
<<<<<<< HEAD
import logging
from src.modules.users.service import UserCreated, ProfileUpdated, UserDeactivated

logger = logging.getLogger(__name__)

async def handle_user_created(event: UserCreated):
    logger.info(f"Event Received: UserCreated - ID: {event.user_id}, Email: {event.email}")

async def handle_profile_updated(event: ProfileUpdated):
    logger.info(f"Event Received: ProfileUpdated - ID: {event.user_id}")

async def handle_user_deactivated(event: UserDeactivated):
    logger.info(f"Event Received: UserDeactivated - ID: {event.user_id}")

def register_all_handlers():
    """Register all system event handlers to the global bus."""
    event_bus.subscribe(UserCreated, handle_user_created)
    event_bus.subscribe(ProfileUpdated, handle_profile_updated)
    event_bus.subscribe(UserDeactivated, handle_user_deactivated)
    logger.info("All event handlers registered successfully.")
# event_bus.subscribe("LessonCompleted", on_lesson_completed)
=======


def register_all_handlers() -> None:
    """Register all module event handlers. Called during app startup."""
    # from src.modules.gamification.engine import on_lesson_completed
    # event_bus.subscribe("LessonCompleted", on_lesson_completed)
>>>>>>> 3c40219 (chore: initial commit)
    _ = event_bus  # Will be used when handlers are registered
