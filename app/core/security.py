from starlette.types import ASGIApp, Message, Receive, Scope, Send


class SecurityHeadersMiddleware:
    """Add security headers to HTTP responses."""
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

        async def send_with_security_headers(
            message: Message,
        ) -> None:
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))

                security_headers = {
                    b"x-content-type-options": b"nosniff",
                    b"x-frame-options": b"DENY",
                    b"referrer-policy": b"no-referrer",
                    b"permissions-policy": (
                        b"camera=(), microphone=(), geolocation=()"
                    ),
                    b"cache-control": b"no-store",
                }

                if scope["path"] not in {"/docs", "/redoc"}:
                    security_headers[b"content-security-policy"] = (
                        b"default-src 'self'; "
                        b"script-src 'self'; "
                        b"style-src 'self'; "
                        b"img-src 'self' data:; "
                        b"connect-src 'self'; "
                        b"object-src 'none'; "
                        b"frame-ancestors 'none'; "
                        b"base-uri 'none'; "
                        b"form-action 'self'"
                    )

                if scope.get("scheme") == "https":
                    security_headers[b"strict-transport-security"] = (
                        b"max-age=31536000"
                    )

                headers = [
                    (name, value)
                    for name, value in headers
                    if name.lower() not in security_headers
                ]

                headers.extend(security_headers.items())
                message["headers"] = headers
            await send(message)

        await self.app(
            scope,
            receive,
            send_with_security_headers,
        )