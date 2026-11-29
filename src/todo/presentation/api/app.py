import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from todo.domain.common.exceptions import AppError

from .config import ApiConfig
from .routes import groups_router, tasks_router

logger = logging.getLogger(__name__)


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    if exc.status >= 500:
        logger.error("Application error", exc_info=exc)

    return JSONResponse(status_code=exc.status, content={"code": type(exc).__name__, "detail": exc.message})


def create_api(config: ApiConfig) -> FastAPI:
    app = FastAPI(title="Todo service", version="1.0.0")

    app.include_router(tasks_router)
    app.include_router(groups_router)
    app.add_exception_handler(AppError, app_error_handler)  # type: ignore[arg-type]

    @app.get("/health", include_in_schema=False)
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app
