"""Event handler registry — maps event types to handler coroutines."""

from src.shared.events.bus import event_bus


def register_all_handlers() -> None:
    """Register all module event handlers. Called during app startup."""
    # from src.modules.gamification.engine import on_lesson_completed
    # event_bus.subscribe("LessonCompleted", on_lesson_completed)
    _ = event_bus  # Will be used when handlers are registered
