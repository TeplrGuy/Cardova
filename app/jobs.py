def should_retry(attempt, max_attempts=3):
    return attempt <= max_attempts


def run_job(operation):
    try:
        return operation()
    except Exception:
        return None
