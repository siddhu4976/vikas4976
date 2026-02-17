import logging

import pytest

import module


def setup_function() -> None:
    module.metrics.calls = 0
    module.metrics.failures = 0
    module.metrics.total_duration_seconds = 0.0
    module.metrics.last_duration_seconds = 0.0
    module.metrics._durations.clear()


def test_divide_success_updates_metrics_and_logs(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.INFO)

    result = module.divide(10, 2)

    assert result == 5
    assert module.metrics.calls == 1
    assert module.metrics.failures == 0
    assert module.metrics.last_duration_seconds >= 0
    assert module.metrics.average_duration_seconds >= 0
    assert "divide.start" in caplog.text
    assert "divide.success" in caplog.text


def test_divide_failure_updates_failure_metrics_and_logs(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.INFO)

    with pytest.raises(ZeroDivisionError):
        module.divide(10, 0)

    assert module.metrics.calls == 1
    assert module.metrics.failures == 1
    assert "divide.start" in caplog.text
    assert "divide.failure" in caplog.text
