
"""Base service with logging and audit trail hooks."""

import structlog


class BaseService:
    """Base class for domain services — provides structured logging."""

    def __init__(self) -> None:
        self.logger = structlog.get_logger(service=self.__class__.__name__)
