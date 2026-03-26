"""Multi-tenant middleware — extracts org_id from JWT into request state."""

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response


class TenantMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # org_id will be extracted from the JWT token in auth dependency
        # and placed into request.state for downstream use
        request.state.org_id = None
        return await call_next(request)
