"""LMS Platform — FastAPI Application Factory."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
<<<<<<< HEAD

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.modules.auth.api import router as auth_router
from src.modules.users.api import router as users_router
from src.settings import settings
from src.shared.exception_handlers import register_handlers
from src.api.v1.health import router as  health_router
from src.shared.middlewares.logging import StructuredLoggingMiddleware
from src.shared.middlewares.tenant import TenantMiddleware
from src.shared.events.handlers import register_all_handlers

async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Startup and shutdown lifecycle events."""
    # --- Startup ---
    register_all_handlers()
    yield
    # --- Shutdown ---
    # Close DB pool, Redis connections, flush telemetry, etc.
=======
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.settings import settings
from src.infra.database.engine import init_engine, get_engine
from src.api.v1.health import router as health_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Startup and shutdown lifecycle events."""

    # --- Startup ---
    init_engine()

    yield

    # --- Shutdown ---
    engine = get_engine()
    await engine.dispose()
>>>>>>> 3c40219 (chore: initial commit)


def create_app() -> FastAPI:
    """Application factory — assembles routers, middleware, and lifespan."""
<<<<<<< HEAD
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
=======
    # Swagger/ReDoc/OpenAPI: on in dev/staging (default ENVIRONMENT=development); off in production only
    _openapi = settings.DEBUG or settings.ENVIRONMENT != "production"
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        docs_url="/docs" if _openapi else None,
        redoc_url="/redoc" if _openapi else None,
        openapi_url="/openapi.json" if _openapi else None,
>>>>>>> 3c40219 (chore: initial commit)
        lifespan=lifespan,
    )

    _register_middleware(app)
    _register_routers(app)
    _register_exception_handlers(app)

    return app


def _register_middleware(app: FastAPI) -> None:
    app.add_middleware(
        CORSMiddleware,
<<<<<<< HEAD
        #allow_origins=settings.CORS_ORIGINS,
        allow_origins=["*"],
=======
        allow_origins=settings.CORS_ORIGINS,
>>>>>>> 3c40219 (chore: initial commit)
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
<<<<<<< HEAD
    app.add_middleware(StructuredLoggingMiddleware)
    app.add_middleware(TenantMiddleware)


=======
>>>>>>> 3c40219 (chore: initial commit)


def _register_routers(app: FastAPI) -> None:
    """Register module routers."""
    app.include_router(health_router, prefix="/api/v1", tags=["health"])
<<<<<<< HEAD
    app.include_router(auth_router, prefix="/api/v1", tags=["auth"])
    app.include_router(users_router, prefix="/api/v1", tags=["users"])


def _register_exception_handlers(app: FastAPI) -> None:
    register_handlers(app)

app = create_app()
=======


def _register_exception_handlers(app: FastAPI) -> None:
    pass


# ✅ Single app instance
app = create_app()
>>>>>>> 3c40219 (chore: initial commit)
