import os
import sqlite3
from contextlib import closing

DB_PATH = os.environ.get("HRS_DB_PATH", "hrs.db")


def reporting_db_password() -> str:
    # Supplied at runtime (Key Vault reference in production); never in source.
    return os.environ["HRS_REPORTING_DB_PASSWORD"]


def get_conn():
    return sqlite3.connect(DB_PATH)


def find_projects_by_client(client_name, owner_id):
    with closing(get_conn()) as conn:
        return conn.execute(
            "SELECT id, name, client FROM projects WHERE client = ? AND owner_id = ?",
            (client_name, owner_id),
        ).fetchall()


def get_project(project_id):
    with closing(get_conn()) as conn:
        return conn.execute(
            "SELECT id, name, client, owner_id FROM projects WHERE id = ?", (project_id,)
        ).fetchone()
