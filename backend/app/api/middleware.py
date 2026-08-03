"""Request logging + metrics middleware (WBS 1.7.4)."""

from __future__ import annotations

import logging
import time
from collections.abc import Awaitable, Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.core.metrics import metrics

logger = logging.getLogger("app.request")


class RequestObservabilityMiddleware(BaseHTTPMiddleware):
    """Log each request and record latency + status metrics."""

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            metrics.inc("http_requests_total", method=request.method, status="500")
            metrics.inc("http_errors_total")
            logger.exception(
                "Unhandled error",
                extra={"method": request.method, "path": request.url.path},
            )
            raise

        duration_ms = round((time.perf_counter() - start) * 1000, 2)
        # Use the route template where available to keep label cardinality low.
        route = request.scope.get("route")
        path = getattr(route, "path", request.url.path)
        metrics.inc(
            "http_requests_total", method=request.method, status=str(response.status_code)
        )
        if response.status_code >= 500:
            metrics.inc("http_errors_total")

        logger.info(
            "%s %s -> %s (%sms)",
            request.method,
            path,
            response.status_code,
            duration_ms,
            extra={
                "method": request.method,
                "path": path,
                "status": response.status_code,
                "duration_ms": duration_ms,
            },
        )
        return response
