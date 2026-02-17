"""Module instrumented with logging and in-memory metrics."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class MetricsCollector:
    """Collects call counts and total execution time for module operations."""

    calls: int = 0
    failures: int = 0
    total_duration_seconds: float = 0.0
    last_duration_seconds: float = 0.0
    _durations: list[float] = field(default_factory=list)

    def record(self, duration_seconds: float, failed: bool = False) -> None:
        self.calls += 1
        self.last_duration_seconds = duration_seconds
        self.total_duration_seconds += duration_seconds
        self._durations.append(duration_seconds)
        if failed:
            self.failures += 1

    @property
    def average_duration_seconds(self) -> float:
        if not self._durations:
            return 0.0
        return self.total_duration_seconds / len(self._durations)


metrics = MetricsCollector()


def divide(numerator: float, denominator: float) -> float:
    """Divide two numbers with structured logging and simple metrics collection."""

    logger.info("divide.start", extra={"numerator": numerator, "denominator": denominator})
    start = time.perf_counter()

    try:
        result = numerator / denominator
    except Exception:
        duration = time.perf_counter() - start
        metrics.record(duration, failed=True)
        logger.exception(
            "divide.failure",
            extra={
                "numerator": numerator,
                "denominator": denominator,
                "duration_seconds": duration,
                "calls": metrics.calls,
                "failures": metrics.failures,
            },
        )
        raise

    duration = time.perf_counter() - start
    metrics.record(duration, failed=False)
    logger.info(
        "divide.success",
        extra={
            "numerator": numerator,
            "denominator": denominator,
            "result": result,
            "duration_seconds": duration,
            "calls": metrics.calls,
            "failures": metrics.failures,
            "avg_duration_seconds": metrics.average_duration_seconds,
        },
    )
    return result
