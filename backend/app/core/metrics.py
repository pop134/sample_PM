"""Lightweight in-process metrics registry (WBS 1.7.4).

Dependency-free counters/gauges exposed in Prometheus text format at /metrics.
Swap for prometheus_client in a larger deployment; the interface is compatible.
"""

from __future__ import annotations

from collections import defaultdict
from threading import Lock


class Metrics:
    def __init__(self) -> None:
        self._counters: dict[tuple[str, tuple[tuple[str, str], ...]], float] = (
            defaultdict(float)
        )
        self._gauges: dict[str, float] = {}
        self._lock = Lock()

    def inc(self, name: str, value: float = 1.0, **labels: str) -> None:
        key = (name, tuple(sorted(labels.items())))
        with self._lock:
            self._counters[key] += value

    def set_gauge(self, name: str, value: float) -> None:
        with self._lock:
            self._gauges[name] = value

    def render(self) -> str:
        """Render all metrics in Prometheus text exposition format."""
        lines: list[str] = []
        with self._lock:
            for (name, labels), value in sorted(self._counters.items()):
                label_str = (
                    "{" + ",".join(f'{k}="{v}"' for k, v in labels) + "}"
                    if labels
                    else ""
                )
                lines.append(f"{name}{label_str} {value}")
            for name, value in sorted(self._gauges.items()):
                lines.append(f"{name} {value}")
        return "\n".join(lines) + "\n"


metrics = Metrics()
