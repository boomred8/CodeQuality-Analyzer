from starlette.datastructures import Headers
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from app.core.config import settings


class RequestGuardMiddleware:
    """Validate browser origin and request content type."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:

        if (
            scope["type"] != "http"
            or scope["method"] != "POST"
            or not scope["path"].startswith("/api/analyze/")
        ):
            await self.app(scope, receive, send)
            return

        headers = Headers(scope=scope)

        content_encoding = (
            headers.get("content-encoding", "identity")
            .strip()
            .lower()
        )

        if content_encoding != "identity":
            await self._reject(
                scope, receive, send,
                415, "Unsupported content encoding.",
            )
            return

        if len(headers.getlist("content-type")) != 1:
            await self._reject(
                scope, receive, send,
                400, "Invalid Content-Type header.",
            )
            return

        origin = headers.get("origin")

        if (
            origin is not None
            and origin not in settings.allowed_origins
        ):
            await self._reject(
                scope, receive, send,
                403, "Origin is not allowed.",
            )
            return

        if headers.get("sec-fetch-site") == "cross-site":
            await self._reject(
                scope, receive, send,
                403, "Cross-site request is not allowed.",
            )
            return

        content_type = (
            headers.get("content-type", "")
            .split(";", 1)[0]
            .strip()
            .lower()
        )

        expected_types = {
            "/api/analyze/code": "application/json",
            "/api/analyze/file": "multipart/form-data",
        }

        expected = expected_types.get(scope["path"])

        if expected and content_type != expected:
            await self._reject(
                scope, receive, send,
                415, "Unsupported media type.",
            )
            return

        await self.app(scope, receive, send)

    @staticmethod
    async def _reject(
        scope: Scope,
        receive: Receive,
        send: Send,
        status_code: int,
        detail: str,
    ) -> None:

        response = JSONResponse(
            status_code=status_code,
            content={"detail": detail},
        )

        await response(scope, receive, send)
