"""Small ASGI request-body limiter for the prediction route."""

from __future__ import annotations

import json
from typing import Any, Awaitable, Callable


class RequestBodyTooLarge(Exception):
    pass


class PredictionBodyLimitMiddleware:
    def __init__(
        self,
        app: Callable[..., Awaitable[None]],
        *,
        max_bytes: int,
        max_upload_bytes: int,
    ) -> None:
        self.app = app
        self.max_bytes = max_bytes
        self.max_upload_bytes = max_upload_bytes

    async def __call__(self, scope: dict[str, Any], receive: Callable[..., Awaitable[Any]], send: Callable[..., Awaitable[None]]) -> None:
        if not (
            scope.get("type") == "http"
            and scope.get("method") == "POST"
            and scope.get("path") in {"/predict", "/predict/file"}
        ):
            await self.app(scope, receive, send)
            return

        upload_route = scope.get("path") == "/predict/file"
        route_limit = self.max_upload_bytes if upload_route else self.max_bytes
        headers = {key.lower(): value for key, value in scope.get("headers", [])}
        content_length = headers.get(b"content-length")
        if content_length:
            try:
                if int(content_length) > route_limit:
                    await self._send_too_large(send, route_limit)
                    return
            except ValueError:
                pass

        received_bytes = 0

        async def limited_receive() -> dict[str, Any]:
            nonlocal received_bytes
            message = await receive()
            if message.get("type") == "http.request":
                received_bytes += len(message.get("body", b""))
                if received_bytes > route_limit:
                    raise RequestBodyTooLarge
            return message

        try:
            await self.app(scope, limited_receive, send)
        except RequestBodyTooLarge:
            await self._send_too_large(send, route_limit)

    async def _send_too_large(
        self, send: Callable[..., Awaitable[None]], route_limit: int
    ) -> None:
        body = json.dumps(
            {"detail": f"Request body exceeds the {route_limit}-byte limit."}
        ).encode("utf-8")
        await send(
            {
                "type": "http.response.start",
                "status": 413,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(body)).encode("ascii")),
                    (b"cache-control", b"no-store"),
                ],
            }
        )
        await send({"type": "http.response.body", "body": body})
