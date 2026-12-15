from starlette.datastructures import Headers
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from app.core.config import settings


class RequestSizeLimitMiddleware:
    """Limit HTTP request body size."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        if scope["method"] not in {
            "POST",
            "PUT",
            "PATCH",
            "DELETE",
        }:
            await self.app(scope, receive, send)
            return

        headers = Headers(scope=scope)

        content_lengths = headers.getlist(
            "content-length"
        )

        if len(content_lengths) > 1:
            await self._reject(
                scope, receive, send,
                400, "Invalid Content-Length.",
            )
            return

        if content_lengths:
            try:
                content_length = int(content_lengths[0])

                if content_length < 0:
                    raise ValueError

            except ValueError:
                await self._reject(
                    scope, receive, send,
                    400, "Invalid Content-Length.",
                )
                return

            if content_length > settings.max_request_size:
                await self._reject(
                    scope, receive, send,
                    413, "Request body is too large.",
                )
                return

        body = bytearray()

        while True:
            message = await receive()

            if message["type"] == "http.disconnect":
                return

            chunk = message.get("body", b"")

            if (
                len(body) + len(chunk)
                > settings.max_request_size
            ):
                await self._reject(
                    scope, receive, send,
                    413, "Request body is too large.",
                )
                return

            body.extend(chunk)

            if not message.get("more_body", False):
                break

        delivered = False

        async def replay_body():
            nonlocal delivered

            if not delivered:
                delivered = True

                return {
                    "type": "http.request",
                    "body": bytes(body),
                    "more_body": False,
                }

            return await receive()

        await self.app(
            scope,
            replay_body,
            send,
        )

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
