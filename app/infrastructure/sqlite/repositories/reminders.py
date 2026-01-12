import sqlite3



class SqliteRemindersRepo:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn


    def ensure_row(self, user_id: int) -> None:
        self._conn.execute(
            """
            INSERT OR IGNORE INTO reminders(user_id, is_enabled, inactivity_days, notify_hour)
            VALUES (?, 0, 2, 19)
            """,
            (user_id,),
        )

    def set_enabled(self, user_id: int, enabled: bool) -> None:
        self._conn.execute(
            "UPDATE reminders SET is_enabled=? WHERE user_id=?",
            (1 if enabled else 0, user_id),
        )

    def set_inactivity_days(self, user_id: int, days: int) -> None:
        self._conn.execute(
            "UPDATE reminders SET inactivity_days=? WHERE user_id=?",
            (int(days), user_id),
        )

    def set_notify_hour(self, user_id: int, hour: int) -> None:
        self._conn.execute(
            "UPDATE reminders SET notify_hour=? WHERE user_id=?",
            (int(hour), user_id),
        )

    def get(self, user_id: int) -> dict:
        row = self._conn.execute(
            "SELECT * FROM reminders WHERE user_id=?",
            (user_id,),
        ).fetchone()
        return dict(row) if row else {}

    def list_enabled(self) -> list[dict]:
        rows = self._conn.execute(
            "SELECT * FROM reminders WHERE is_enabled=1"
        ).fetchall()
        return [dict(r) for r in rows]

    def set_last_notified(self, user_id: int, iso_ts: str) -> None:
        self._conn.execute(
            "UPDATE reminders SET last_notified_at=? WHERE user_id=?",
            (iso_ts, user_id),
        )
