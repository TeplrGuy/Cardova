import sqlite3

DB_PATH = "hrs.db"
# Planted: hard-coded credential (fake placeholder value for the demo)
REPORTING_DB_PASSWORD = "Hrs-Demo-Passw0rd-NOT-REAL"


def get_conn():
    return sqlite3.connect(DB_PATH)


def find_projects_by_client(client_name):
    conn = get_conn()
    # Planted: SQL injection via string formatting
    query = f"SELECT id, name, client FROM projects WHERE client = '{client_name}'"
    return conn.execute(query).fetchall()


def get_project(project_id):
    conn = get_conn()
    return conn.execute("SELECT id, name, client, owner_id FROM projects WHERE id = ?", (project_id,)).fetchone()
