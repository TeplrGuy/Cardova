import os
import sqlite3
from contextlib import closing

DB_PATH = os.environ.get("HRS_DB_PATH", "hrs.db")


def get_conn():
    return sqlite3.connect(DB_PATH)


def initialize_schema():
    with closing(get_conn()) as conn, conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS projects "
            "(id INTEGER PRIMARY KEY, name TEXT NOT NULL, "
            "client TEXT NOT NULL, owner_id TEXT NOT NULL)"
        )


def find_projects_by_client(client_name, owner_id):
    with closing(get_conn()) as conn:
        return conn.execute(
            "SELECT id, name, client FROM projects WHERE client = ? AND owner_id = ?",
            (client_name, owner_id),
        ).fetchall()


def get_project(project_id, owner_id):
    with closing(get_conn()) as conn:
        return conn.execute(
            "SELECT id, name, client FROM projects WHERE id = ? AND owner_id = ?",
            (project_id, owner_id),
        ).fetchone()
