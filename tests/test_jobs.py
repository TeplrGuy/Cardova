def test_retry_limit():
    from app.jobs import should_retry

    assert should_retry(3, max_attempts=3)
