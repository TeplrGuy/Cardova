"""Threshold checks for the local performance smoke test."""


def passes_thresholds(requests, failures, p95_ms):
    return (
        requests > 0
        and failures / requests < 0.01
        and p95_ms is not None
        and p95_ms < 500
    )
