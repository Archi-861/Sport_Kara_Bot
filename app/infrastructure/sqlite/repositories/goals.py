import sqlite3
from datetime import date as dt_date
from app.domain.models.goal import Goal


class SqliteGoalsRepo:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    def add(
        self,
        user_id: int,
        goal_type: str,
        activity: str | None,
        period: str,
        period_start: dt_date,
        period_end: dt_date,
        target_value: float,
        title: str | None,
    ) -> int:
        cur = self._conn.execute(
            """
            INSERT INTO goals(user_id, goal_type, activity, period, period_start, period_end, target_value, title)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                goal_type,
                activity,
                period,
                period_start.isoformat(),
                period_end.isoformat(),
                float(target_value),
                title,
            ),
        )
        return int(cur.lastrowid)


    def _row_to_goal(self, r) -> Goal:
        return Goal(
            id=r["id"],
            user_id=r["user_id"],
            goal_type=r["goal_type"],
            activity=r["activity"],
            period=r["period"],
            period_start=dt_date.fromisoformat(r["period_start"]),
            period_end=dt_date.fromisoformat(r["period_end"]),
            target_value=float(r["target_value"]),
            is_achieved=bool(r["is_achieved"]),
            achieved_at=r["achieved_at"],
            title=r["title"],
        )


    def list_for_date(self, user_id: int, on_date: dt_date) -> list[Goal]:
        rows = self._conn.execute(
            """
            SELECT * FROM goals
            WHERE user_id = ?
              AND period_start <= ?
              AND period_end >= ?
            ORDER BY id DESC
            """,
            (user_id, on_date.isoformat(), on_date.isoformat()),
        ).fetchall()
        return [self._row_to_goal(r) for r in rows]

    def list_active_for_date(self, user_id: int, on_date: dt_date) -> list[Goal]:
        rows = self._conn.execute(
            """
            SELECT * FROM goals
            WHERE user_id = ?
              AND is_achieved = 0
              AND period_start <= ?
              AND period_end >= ?
            ORDER BY id DESC
            """,
            (user_id, on_date.isoformat(), on_date.isoformat()),
        ).fetchall()
        return [self._row_to_goal(r) for r in rows]

    def mark_achieved(self, goal_id: int, achieved_at_iso: str) -> None:
        self._conn.execute(
            "UPDATE goals SET is_achieved = 1, achieved_at = ? WHERE id = ?",
            (achieved_at_iso, goal_id),
        )

    def exists_active(
            self,
            user_id: int,
            goal_type: str,
            activity: str | None,
            period: str,
            period_start: dt_date,
            period_end: dt_date,
            target_value: float,
    ) -> bool:
        row = self._conn.execute(
            """
            SELECT 1
            FROM goals
            WHERE user_id = ?
              AND is_achieved = 0
              AND goal_type = ?
              AND (activity IS ? OR activity = ?)
              AND period = ?
              AND period_start = ?
              AND period_end = ?
              AND target_value = ?
            LIMIT 1
            """,
            (
                user_id,
                goal_type,
                activity,
                activity,
                period,
                period_start.isoformat(),
                period_end.isoformat(),
                float(target_value),
            ),
        ).fetchone()
        return row is not None

    def add_goal(
            self,
            user_id: int,
            goal_type: str,
            target_value: float,
            period: str,
            period_start: dt_date,
            period_end: dt_date,
            activity: str | None,
            title: str | None,
    ) -> int:
        return self.add(
            user_id=user_id,
            goal_type=goal_type,
            activity=activity,
            period=period,
            period_start=period_start,
            period_end=period_end,
            target_value=target_value,
            title=title,
        )


    def delete_for_period(self, user_id: int, period_start: dt_date, period_end: dt_date) -> int:
        cur = self._conn.execute(
            """
            DELETE FROM goals
            WHERE user_id = ?
              AND period_start = ?
              AND period_end = ?
            """,
            (user_id, period_start.isoformat(), period_end.isoformat()),
        )
        return cur.rowcount



    def delete(self, user_id: int, goal_id: int) -> int:
        cur = self._conn.execute(
            "DELETE FROM goals WHERE id=? AND user_id=?",
            (int(goal_id), int(user_id)),
        )
        return int(cur.rowcount)