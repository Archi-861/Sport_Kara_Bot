import sqlite3
from pathlib import Path
from app.config import DB_PATH


def create_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    schema_path = Path(__file__).with_name("schema.sql")
    sql = schema_path.read_text(encoding="utf-8")
    conn = create_connection()
    try:
        conn.executescript(sql)
        conn.commit()
    finally:
        conn.close()
