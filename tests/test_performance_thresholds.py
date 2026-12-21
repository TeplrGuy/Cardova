import pytest

from performance.thresholds import passes_thresholds


@pytest.mark.parametrize(
    ("requests", "failures", "p95", "expected"),
    [(0, 0, None, False), (100, 1, 200, False), (100, 0, 500, False), (101, 1, 499, True)],
)
def test_performance_thresholds(requests, failures, p95, expected):
    assert passes_thresholds(requests, failures, p95) is expected
