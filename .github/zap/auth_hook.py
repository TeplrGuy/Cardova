import json
import os
import re
from urllib.parse import urlsplit
from urllib.request import urlopen


def zap_started(zap, target):
    base = os.environ["DAST_FIXTURE_URL"].rstrip("/")
    parsed = urlsplit(base)
    if parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost", "host.docker.internal"}:
        raise ValueError("DAST_FIXTURE_URL must point to a local HTTP fixture")
    if parsed.username or parsed.password or parsed.path or parsed.query or parsed.fragment:
        raise ValueError("DAST_FIXTURE_URL must contain only an origin")
    with urlopen(f"{base}/__dast/token", timeout=10) as response:
        token = json.load(response)["token"]
    if not isinstance(token, str) or not token:
        raise ValueError("Synthetic DAST token is missing")
    result = zap.replacer.add_rule(
        "synthetic fixture authorization",
        "true",
        "REQ_HEADER",
        "false",
        "Authorization",
        f"Bearer {token}",
        url=f"^{re.escape(base)}/projects(?:/.*|\\?.*)?$",
    )
    if result != "OK":
        raise RuntimeError(f"Unable to configure synthetic authorization: {result}")
