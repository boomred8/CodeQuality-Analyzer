from collections import deque
from threading import Lock
from time import monotonic

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from app.core.config import settings


class RateLimiter:
    """Thread-safe, in-memory sliding window rate limiter."""

    def __init__(
        self,
        max_requests: int,
        window_seconds: int,
        max_clients: int = 1000,
    ) -> None:

        self._max_requests = max_requests
        self._window_seconds = window_seconds
        self._max_clients = max_clients

        self._clients: dict[str, deque[float]] = {}
        self._lock = Lock()

    def allow(self, client_id: str) -> bool:
        now = monotonic()
        cutoff = now - self._window_seconds

        with self._lock:

            expired_clients = []

            for key, timestamps in self._clients.items():

                while timestamps and timestamps[0] <= cutoff:
                    timestamps.popleft()

                if not timestamps:
                    expired_clients.append(key)

            for key in expired_clients:
                del self._clients[key]

            if client_id not in self._clients:

                if len(self._clients) >= self._max_clients:
                    return False

                self._clients[client_id] = deque()

            timestamps = self._clients[client_id]

            if len(timestamps) >= self._max_requests:
                return False

            timestamps.append(now)

            return True


class RateLimitMiddleware:
    """Rate-limit analysis requests."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

        self._limiter = RateLimiter(
            max_requests=settings.rate_limit_requests,
            window_seconds=settings.rate_limit_window,
        )

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:

        if (
            scope["type"] == "http"
            and scope["method"] == "POST"
            and scope["path"].startswith("/api/analyze/")
        ):

            client = scope.get("client")

            client_id = (
                client[0]
                if client
                else "unknown"
            )

            if not self._limiter.allow(client_id):

                response = JSONResponse(
                    status_code=429,
                    content={
                        "detail": "Too many requests.",
                    },
                    headers={
                        "Retry-After": str(
                            settings.rate_limit_window
                        ),
                    },
                )

                await response(scope, receive, send)
                return

        await self.app(scope, receive, send)
