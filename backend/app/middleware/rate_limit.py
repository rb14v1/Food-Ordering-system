import time
from collections import defaultdict, deque
from typing import Deque, Dict, Tuple

from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint


class RateLimitMiddleware(BaseHTTPMiddleware):
    """In-memory sliding-window rate limiter for auth and API endpoints."""

    def __init__(
        self,
        app,
        auth_limit: int = 30,
        general_limit: int = 200,
        window_seconds: int = 60,
    ) -> None:
        super().__init__(app)
        self.auth_limit = auth_limit
        self.general_limit = general_limit
        self.window_seconds = window_seconds
        self._hits: Dict[Tuple[str, str], Deque[float]] = defaultdict(deque)

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        if request.url.path == "/health" or request.method == "OPTIONS":
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        is_auth = request.url.path.startswith("/api/v1/auth")
        bucket = "auth" if is_auth else "api"
        limit = self.auth_limit if is_auth else self.general_limit

        now = time.monotonic()
        cutoff = now - self.window_seconds
        key = (client_ip, bucket)
        timestamps = self._hits[key]

        while timestamps and timestamps[0] < cutoff:
            timestamps.popleft()

        if len(timestamps) >= limit:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "success": False,
                    "error": {
                        "code": "RATE_LIMIT_EXCEEDED",
                        "message": "Too many requests. Please try again later.",
                        "status_code": 429,
                    },
                },
            )

        timestamps.append(now)
        return await call_next(request)
