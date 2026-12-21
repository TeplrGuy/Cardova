"""Proof tests written by the review-verify skill. Each one FAILS on the planted code."""
import inspect
import sqlite3

import pytest

from app import db


def _find(client):
    kwargs = {"owner_id": 1} if "owner_id" in inspect.signature(db.find_projects_by_client).parameters else {}
    return db.find_projects_by_client(client, **kwargs)


def test_planted_1_sql_injection_returns_nothing(seeded):
    assert _find("x' OR '1'='1") == []


def test_planted_9_connections_are_closed(seeded, monkeypatch):
    opened, real = [], sqlite3.connect
    monkeypatch.setattr(sqlite3, "connect", lambda *a, **k: opened.append(real(*a, **k)) or opened[-1])
    _find("Contoso")
    db.get_project(1)
    assert opened, "expected the data layer to open a connection"
    for conn in opened:
        with pytest.raises(sqlite3.ProgrammingError):
            conn.execute("SELECT 1")  # raises only if the connection was closed


def test_planted_3_no_credential_in_source():
    assert "REPORTING_DB_PASSWORD" not in vars(db) or not isinstance(vars(db)["REPORTING_DB_PASSWORD"], str)
