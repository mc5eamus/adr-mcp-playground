"""Request-ID middleware.

Assigns a unique identifier to each request for log correlation.
Reads an existing ``X-Request-ID`` header if present; otherwise generates
a new UUID-4 value. The ID is propagated via a ContextVar so that all
log records emitted during the request carry the same identifier.
"""

import uuid

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.loggingConfig import REQUEST_ID_CTX_VAR


class RequestIdMiddleware:
    """Pure ASGI middleware that sets a per-request correlation ID."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] not in ("http", "websocket"):
            await self.app(scope, receive, send)
            return

        # Extract from incoming headers or generate
        headers = dict(scope.get("headers", []))
        requestId = (
            headers.get(b"x-request-id", b"").decode() or str(uuid.uuid4())
        )

        token = REQUEST_ID_CTX_VAR.set(requestId)

        async def sendWithRequestId(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                headers.append((b"x-request-id", requestId.encode()))
                message["headers"] = headers
            await send(message)

        try:
            await self.app(scope, receive, sendWithRequestId)
        finally:
            REQUEST_ID_CTX_VAR.reset(token)
