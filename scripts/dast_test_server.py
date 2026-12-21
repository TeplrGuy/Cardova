"""Serve a loopback-only application fixture for authenticated passive DAST."""

import json
import os
import signal
import sqlite3
import threading
import time
from contextlib import closing
from types import SimpleNamespace

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from waitress import serve

from app import auth, db
from app.main import app

TENANT = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
CLIENT = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
OWNER = "cccccccc-cccc-4ccc-8ccc-cccccccccccc"


def main():
    if os.environ.get("DYNAMIC_TEST_MODE") != "1":
        raise RuntimeError("DYNAMIC_TEST_MODE=1 is required for the synthetic test server")

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    os.environ["ENTRA_TENANT_ID"] = TENANT
    os.environ["ENTRA_CLIENT_ID"] = CLIENT
    auth._signing_keys = lambda tenant: SimpleNamespace(
        get_signing_key_from_jwt=lambda token: SimpleNamespace(key=key.public_key())
    )
    token = jwt.encode(
        {
            "iss": f"https://login.microsoftonline.com/{TENANT}/v2.0",
            "aud": CLIENT,
            "tid": TENANT,
            "oid": OWNER,
            "scp": "access_as_user",
            "exp": int(time.time()) + 600,
        },
        key,
        algorithm="RS256",
    )
    counts = {"/projects": 0, "/projects/1": 0}
    lock = threading.Lock()

    def fixture(environ, start_response):
        path = environ["PATH_INFO"]
        if path in {"/__dast/token", "/__dast/status"}:
            if path == "/__dast/token":
                body = json.dumps({"token": token}).encode()
            else:
                with lock:
                    body = json.dumps(counts).encode()
            start_response(
                "200 OK",
                [("Content-Type", "application/json"), ("Cache-Control", "no-store")],
            )
            return [body]

        def capture(status, headers, exc_info=None):
            if path in counts and status.startswith("200 "):
                with lock:
                    counts[path] += 1
            return start_response(status, headers, exc_info)

        return app(environ, capture)

    def stop(signum, frame):
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, stop)
    database = "file:cardova_dast?mode=memory&cache=shared"
    db.get_conn = lambda: sqlite3.connect(database, uri=True)
    with closing(sqlite3.connect(database, uri=True)) as conn:
        db.initialize_schema()
        with conn:
            conn.execute(
                "INSERT INTO projects (id, name, client, owner_id) VALUES (?, ?, ?, ?)",
                (1, "synthetic-project", "synthetic-client", OWNER),
            )
        serve(fixture, host="127.0.0.1", port=int(os.environ.get("DAST_PORT", "5001")))


if __name__ == "__main__":
    main()
