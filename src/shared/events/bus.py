"""Event bus — in-process for dev, Redis Streams for production."""

from collections import defaultdict
from collections.abc import Callable, Coroutine
from typing import Any

import structlog

from src.shared.events.base_event import BaseEvent

logger = structlog.get_logger()

EventHandler = Callable[[BaseEvent], Coroutine[Any, Any, None]]


class EventBus:
    """Publish/subscribe event bus for inter-module communication."""

    def __init__(self) -> None:
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)

    def subscribe(self, event_type: str, handler: EventHandler) -> None:
        self._handlers[event_type].append(handler)
        logger.info("event_handler_registered", event_type=event_type, handler=handler.__name__)

    async def publish(self, event: BaseEvent) -> None:
        event_type = event.event_type or event.__class__.__name__
        handlers = self._handlers.get(event_type, [])
        logger.info("event_published", event_type=event_type, event_id=str(event.event_id))
        for handler in handlers:
            try:
                await handler(event)
            except Exception:
                logger.exception("event_handler_failed", event_type=event_type, handler=handler.__name__)


# Singleton for the application
event_bus = EventBus()
