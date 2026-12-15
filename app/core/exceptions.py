import logging

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)

async def validation_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """Return validation errors without exposing user input."""
    if not isinstance(exc, RequestValidationError):
        raise exc

    errors = exc.errors()

    logger.warning(
        "Request validation failed. Error count: %d",
        len(errors),
    )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Request validation failed.",
            "error_code": "VALIDATION_ERROR",
        },
    )