"""Structured JSON logging middleware — injects trace_id per request."""

import uuid
from typing import Any

import structlog
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

logger = structlog.get_logger()


class StructuredLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        trace_id = request.headers.get("x-trace-id", str(uuid.uuid4()))
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(trace_id=trace_id)

        log_context: dict[str, Any] = {
            "method": request.method,
            "path": request.url.path,
            "trace_id": trace_id,
        }

        logger.info("request_started", **log_context)
        response = await call_next(request)
        logger.info("request_completed", status_code=response.status_code, **log_context)

        response.headers["x-trace-id"] = trace_id
        return response
