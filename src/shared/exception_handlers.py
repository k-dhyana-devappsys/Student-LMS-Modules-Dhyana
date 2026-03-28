<<<<<<< HEAD


=======
>>>>>>> 3c40219 (chore: initial commit)
"""FastAPI exception handlers — convert AppException to JSON responses."""

from fastapi import FastAPI, Request
from fastapi.responses import ORJSONResponse

from src.shared.exceptions import AppException


async def app_exception_handler(request: Request, exc: AppException) -> ORJSONResponse:
    return ORJSONResponse(
        status_code=exc.status_code,
        content={"success": False, "message": exc.message, "data": None},
    )


def register_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppException, app_exception_handler)  # type: ignore[arg-type]
