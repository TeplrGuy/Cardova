import os
import socket
import sqlite3
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen

from app import __main__ as entrypoint
from app import db


def test_entrypoint_uses_configured_host_and_port(monkeypatch):
    observed = {}
    monkeypatch.setenv("APP_HOST", "127.0.0.2")
    monkeypatch.setenv("PORT", "8123")
    monkeypatch.setattr(entrypoint.db, "initialize_schema", lambda: None)
    monkeypatch.setattr(entrypoint, "serve", lambda app, **kwargs: observed.update(kwargs))
    entrypoint.main()
    assert observed == {"host": "127.0.0.2", "port": 8123}


def test_schema_initialization_preserves_existing_data(monkeypatch, tmp_path):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.initialize_schema()
    with sqlite3.connect(db.DB_PATH) as conn:
        conn.execute("INSERT INTO projects VALUES (1, 'Project', 'Client', 'owner')")
    db.initialize_schema()
    with sqlite3.connect(db.DB_PATH) as conn:
        assert conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0] == 1


def test_production_entrypoint_starts_and_initializes_database(tmp_path):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    path = tmp_path / "startup.db"
    env = os.environ | {"PORT": str(port), "HRS_DB_PATH": str(path)}
    process = subprocess.Popen(
        [sys.executable, "-m", "app"],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        deadline = time.monotonic() + 15
        while True:
            if process.poll() is not None:
                raise AssertionError(f"Application exited with status {process.returncode}")
            try:
                with urlopen(f"http://127.0.0.1:{port}/health", timeout=1) as response:
                    assert response.status == 200
                break
            except (URLError, TimeoutError):
                if time.monotonic() >= deadline:
                    raise AssertionError("Application did not start within 15 seconds") from None
                time.sleep(0.1)
        with sqlite3.connect(path) as conn:
            assert conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0] == 0
    finally:
        process.terminate()
        process.wait(timeout=5)
