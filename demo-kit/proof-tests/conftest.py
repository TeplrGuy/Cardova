import sqlite3

import pytest

from app import db

ROWS = [(1, "Ledger revamp", "Contoso", 1), (2, "Payroll audit", "Contoso", 2), (3, "ERP rollout", "Fabrikam", 1)]


@pytest.fixture()
def seeded(tmp_path, monkeypatch):
    path = tmp_path / "hrs.db"
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE projects (id INTEGER PRIMARY KEY, name TEXT, client TEXT, owner_id INTEGER)")
    conn.executemany("INSERT INTO projects VALUES (?, ?, ?, ?)", ROWS)
    conn.commit(); conn.close()
    monkeypatch.setattr(db, "DB_PATH", str(path))
    return path
