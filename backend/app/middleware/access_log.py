"""Access-log middleware.

Logs every HTTP request/response with method, path, status code, and
duration. Certain paths (health checks, WebSocket upgrades) are excluded
to keep logs focused on meaningful traffic.
"""

import logging
import time

from starlette.types import ASGIApp, Message, Receive, Scope, Send

logger = logging.getLogger(__name__)

excludedPaths = ["/health", "/ws/"]


def excluded_path(path: str) -> bool:
    """Return True when *path* should be omitted from access logs."""
    return any(path.startswith(p) for p in excludedPaths)


class AccessLogMiddleware:
    """Pure ASGI middleware that emits a structured access-log entry."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        if excluded_path(path):
            await self.app(scope, receive, send)
            return

        method = scope.get("method", "")
        startTime = time.perf_counter()
        status_code = 500  # default in case send is never called

        async def capture_status(message: Message) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message.get("status", 500)
            await send(message)

        try:
            await self.app(scope, receive, capture_status)
        finally:
            duration_ms = round((time.perf_counter() - startTime) * 1000, 2)
            logger.info(
                "%s %s → %s (%.2fms)",
                method,
                path,
                status_code,
                duration_ms,
                extra={
                    "method": method,
                    "path": path,
                    "status_code": status_code,
                    "duration_ms": duration_ms,
                },
            )
