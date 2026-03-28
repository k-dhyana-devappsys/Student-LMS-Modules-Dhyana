from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from src.shared.utils.security import decode_jwt_token, TokenExpiredError, TokenInvalidError

class TenantMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip for health checks and public auth routes
        if request.url.path.startswith(("/api/v1/health", "/api/v1/auth/login", "/api/v1/auth/refresh", "/docs", "/openapi.json")):
             return await call_next(request)

        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            try:
                payload = decode_jwt_token(token)
                org_id = payload.get("org_id")
                request.state.org_id = org_id
            except (TokenExpiredError, TokenInvalidError):
                # We don't block here, let get_current_user dependency handle 401
                request.state.org_id = None
        else:
            request.state.org_id = None
            
        return await call_next(request)
