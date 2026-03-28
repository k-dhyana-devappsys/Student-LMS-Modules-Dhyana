import time
import uuid
import structlog
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

logger = structlog.get_logger()

class StructuredLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        trace_id = request.headers.get("X-Trace-ID", str(uuid.uuid4()))
        
        # Add trace_id to context-local logger
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(trace_id=trace_id)
        
        request.state.trace_id = trace_id
        
        start_time = time.perf_counter()
        
        try:
            response: Response = await call_next(request)
            
            process_time = time.perf_counter() - start_time
            
            logger.info(
                "request_processed",
                method=request.method,
                path=request.url.path,
                status_code=response.status_code,
                duration=f"{process_time:.4f}s",
            )
            
            response.headers["X-Trace-ID"] = trace_id
            return response
            
        except Exception as exc:
            process_time = time.perf_counter() - start_time
            logger.exception(
                "request_failed",
                method=request.method,
                path=request.url.path,
                duration=f"{process_time:.4f}s",
                error=str(exc)
            )
            raise
