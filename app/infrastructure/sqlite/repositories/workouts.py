from __future__ import annotations
from datetime import date as dt_date
import sqlite3
from app.domain.models.workout import Workout
from typing import List




class SqliteWorkoutsRepo:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn


    def add(self, workout: Workout) -> None:
        self._conn.execute(
            """
            INSERT INTO workouts(user_id, activity, date, duration_min, distance_km, calories, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                workout.user_id,
                workout.activity,
                workout.date.isoformat(),
                workout.duration_min,
                workout.distance_km,
                workout.calories,
                workout.notes,
            ),
        )



    def list(
        self,
        user_id: int,
        date_from: dt_date,
        date_to: dt_date,
        activity: str | None = None,
        limit: int = 50,
    ) -> list[Workout]:
        params = {
            "user_id": user_id,
            "date_from": date_from.isoformat(),
            "date_to": date_to.isoformat(),
            "limit": limit,
        }

        sql = """
            SELECT user_id, activity, date, duration_min, distance_km, calories, notes
            FROM workouts
            WHERE user_id = :user_id
              AND date BETWEEN :date_from AND :date_to
        """

        if activity:
            sql += " AND activity = :activity"
            params["activity"] = activity

        sql += " ORDER BY date DESC, id DESC LIMIT :limit"

        rows = self._conn.execute(sql, params).fetchall()

        result: list[Workout] = []
        for r in rows:
            result.append(
                Workout(
                    user_id=r["user_id"],
                    activity=r["activity"],
                    date=dt_date.fromisoformat(r["date"]),
                    duration_min=r["duration_min"],
                    distance_km=r["distance_km"],
                    calories=r["calories"],
                    notes=r["notes"],
                )
            )
        return result



    def aggregate(
        self,
        user_id: int,
        date_from: dt_date,
        date_to: dt_date,
        activity: str | None = None,
    ) -> dict:
        params = {
            "user_id": user_id,
            "date_from": date_from.isoformat(),
            "date_to": date_to.isoformat(),
        }

        sql = """
            SELECT
              COUNT(*) AS workouts_count,
              COALESCE(SUM(distance_km), 0) AS distance_km,
              COALESCE(SUM(duration_min), 0) AS duration_min,
              COALESCE(SUM(calories), 0) AS calories
            FROM workouts
            WHERE user_id = :user_id
              AND date BETWEEN :date_from AND :date_to
        """

        if activity:
            sql += " AND activity = :activity"
            params["activity"] = activity

        row = self._conn.execute(sql, params).fetchone()
        return {
            "workouts_count": row["workouts_count"],
            "distance_km": float(row["distance_km"] or 0),
            "duration_min": float(row["duration_min"] or 0),
            "calories": int(row["calories"] or 0),
        }



    def list_all(self, user_id: int) -> List[Workout]:
        rows = self._conn.execute(
            """
            SELECT user_id, activity, date, duration_min, distance_km, calories, notes
            FROM workouts
            WHERE user_id = ?
            ORDER BY date ASC, id ASC
            """,
            (user_id,),
        ).fetchall()

        result: list[Workout] = []
        for r in rows:
            result.append(
                Workout(
                    user_id=r["user_id"],
                    activity=r["activity"],
                    date=dt_date.fromisoformat(r["date"]),
                    duration_min=r["duration_min"],
                    distance_km=r["distance_km"],
                    calories=r["calories"],
                    notes=r["notes"],
                )
            )
        return result
