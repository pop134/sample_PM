"""Async retry with exponential backoff and jitter (WBS 1.1.4)."""

from __future__ import annotations

import asyncio
import logging
import random
from collections.abc import Awaitable, Callable
from typing import TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


class RetryError(Exception):
    """Raised when all retry attempts are exhausted."""


async def retry_async(
    fn: Callable[[], Awaitable[T]],
    *,
    attempts: int = 3,
    base_delay: float = 0.5,
    max_delay: float = 8.0,
    exceptions: tuple[type[Exception], ...] = (Exception,),
) -> T:
    """Call ``fn`` up to ``attempts`` times with exponential backoff.

    Delay for attempt *n* is ``min(base_delay * 2**n, max_delay)`` plus a small
    random jitter to avoid thundering-herd retries.
    """
    last_exc: Exception | None = None
    for attempt in range(attempts):
        try:
            return await fn()
        except exceptions as exc:  # noqa: BLE001 - intentional broad retry
            last_exc = exc
            if attempt == attempts - 1:
                break
            delay = min(base_delay * (2**attempt), max_delay)
            delay += random.uniform(0, base_delay)
            logger.warning(
                "Attempt %d/%d failed (%s); retrying in %.2fs",
                attempt + 1,
                attempts,
                exc,
                delay,
            )
            await asyncio.sleep(delay)
    raise RetryError(f"All {attempts} attempts failed") from last_exc
