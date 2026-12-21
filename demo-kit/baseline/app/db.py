import sqlite3

DB_PATH = "hrs.db"


def get_conn():
    return sqlite3.connect(DB_PATH)
