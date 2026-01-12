from typing import Optional
import sqlite3
from app.domain.models.user import User


class SqliteUsersRepo:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn


    def get_by_tg_id(self, tg_id: int) -> Optional[User]:
        row = self._conn.execute(
            "SELECT id, tg_id, username FROM users WHERE tg_id = ?",
            (tg_id,),
        ).fetchone()

        if not row:
            return None
        return User(id=row["id"], tg_id=row["tg_id"], username=row["username"])


    def add(self, tg_id: int, username: str | None) -> User:
        cur = self._conn.execute(
            "INSERT INTO users(tg_id, username, created_at) VALUES(?,?,datetime('now'))",
            (tg_id, username),
        )
        user_id = cur.lastrowid
        return User(id=user_id, tg_id=tg_id, username=username)
