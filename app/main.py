from pathlib import Path

from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import logging

from fastapi.exceptions import RequestValidationError
from app.core.exceptions import validation_exception_handler

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.api.analysis import router as analysis_router
from app.core.config import settings
from app.core.security import SecurityHeadersMiddleware

from app.core.rate_limiter import RateLimitMiddleware
from app.core.request_guard import RequestGuardMiddleware
from app.core.request_limits import RequestSizeLimitMiddleware

from app.api.file_analysis import router as file_analysis_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)
BASE_DIR = Path(__file__).resolve().parent

templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)

def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Static analysis platform for Python source code.",
        debug=False,
        docs_url=None if settings.is_production else "/docs",
        redoc_url=None if settings.is_production else "/redoc",
        openapi_url=None if settings.is_production else "/openapi.json",
    )

    application.add_middleware(
        RequestSizeLimitMiddleware,
    )
    application.add_middleware(
        RateLimitMiddleware,
    )
    application.add_middleware(
        RequestGuardMiddleware,
    )
    application.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.allowed_hosts,
    )
    application.add_middleware(
        SecurityHeadersMiddleware,
    )

    application.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,
    )
    application.include_router(analysis_router)
    application.include_router(file_analysis_router)

    application.mount(
        "/static",
        StaticFiles(
            directory=str(BASE_DIR / "static"),
            follow_symlink=False,
        ),
        name="static",
    )

    @application.get(
        "/",
        response_class=HTMLResponse,
        include_in_schema=False,
    )
    async def root(request: Request):
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "max_code_length": settings.max_code_length,
                "max_file_size": settings.max_file_size,
            },
        )

    @application.exception_handler(Exception)
    async def handle_unexpected_error(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger.error(
            "Unexpected application error: %s",
            type(exc).__name__,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": "Internal server error",
            },
            headers={
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff",
                "X-Frame-Options": "DENY",
            },
        )
    return application

app = create_app()
