import logging
import re
from time import perf_counter
from uuid import uuid4

from starlette.datastructures import Headers
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.responses import failure

logger = logging.getLogger("uvicorn.error.booknest")


class RequestLoggingMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        started_at = perf_counter()
        incoming = Headers(scope=scope).get("x-request-id", "")
        scope["request_id"] = (
            incoming if re.fullmatch(r"[A-Za-z0-9._-]{1,64}", incoming) else str(uuid4())
        )
        status = 500
        started = False
        replaced = False

        async def capture_status(message: Message) -> None:
            nonlocal status, started, replaced
            if message["type"] == "http.response.start":
                status = message["status"]
                if status == 400 and scope["method"] == "OPTIONS":
                    replaced = True
                    await failure(
                        scope,
                        400,
                        "Origin or method rejected",
                        {"X-Request-ID": scope["request_id"]},
                    )(scope, receive, send)
                    return
                started = True
                message["headers"].append((b"x-request-id", scope["request_id"].encode()))
            if replaced:
                return
            await send(message)

        try:
            await self.app(scope, receive, capture_status)
        except Exception as exc:
            if started:
                raise
            logger.error("request_id=%s exception=%s", scope["request_id"], type(exc).__name__)
            await failure(scope, 500)(scope, receive, capture_status)
        finally:
            logger.info(
                "request_id=%s %s %s %d %.2f ms",
                scope["request_id"],
                scope["method"],
                getattr(scope.get("route"), "path", "<unmatched>"),
                status,
                (perf_counter() - started_at) * 1000,
            )
