import pytest
from app.jobs import run_job, should_retry


def test_retry_is_not_attempted_after_max():
    assert not should_retry(4, max_attempts=3)
    assert should_retry(3, max_attempts=3)


def test_job_exception_is_not_swallowed():
    with pytest.raises(RuntimeError, match="job failed"):
        run_job(lambda: (_ for _ in ()).throw(RuntimeError("job failed")))
