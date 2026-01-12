from __future__ import annotations
from datetime import date
from typing import Protocol, Optional
from app.domain.models.user import User
from app.domain.models.workout import Workout
from app.domain.models.goal import Goal
from typing import List



class UsersRepo(Protocol):
    def get_by_tg_id(self, tg_id: int) -> Optional[User]: ...
    def add(self, tg_id: int, username: str | None) -> User: ...


class WorkoutsRepo(Protocol):
    def add(self, workout: Workout) -> None: ...


    def list(
        self,
        user_id: int,
        date_from: date,
        date_to: date,
        activity: str | None = None,
        limit: int = 50,
    ) -> list[Workout]: ...


    def aggregate(
            self,
            user_id: int,
            date_from: date,
            date_to: date,
            activity: str | None = None,
    ) -> dict: ...


    def list_all(self, user_id: int) -> List[Workout]: ...


class GoalsRepo(Protocol):
    def add(
        self,
        user_id: int,
        goal_type: str,
        activity: str | None,
        period: str,
        period_start: date,
        period_end: date,
        target_value: float,
        title: str | None,
    ) -> int: ...


    def list_for_date(self, user_id: int, on_date: date) -> list[Goal]: ...


    def list_active_for_date(self, user_id: int, on_date: date) -> list[Goal]: ...


    def mark_achieved(self, goal_id: int, achieved_at_iso: str) -> None: ...


    def exists_active(
            self,
            user_id: int,
            goal_type: str,
            activity: str | None,
            period: str,
            period_start: date,
            period_end: date,
            target_value: float,
    ) -> bool: ...


    def add_goal(
            self,
            user_id: int,
            goal_type: str,
            target_value: float,
            period: str,
            period_start,
            period_end,
            activity: str | None,
            title: str | None,
    ) -> int: ...


    def delete(self, user_id: int, goal_id: int) -> int: ...


    def delete_for_period(self, user_id: int, period_start: date, period_end: date) -> int: ...


class RemindersRepo(Protocol):
    def ensure_row(self, user_id: int) -> None: ...
    def set_enabled(self, user_id: int, enabled: bool) -> None: ...
    def set_inactivity_days(self, user_id: int, days: int) -> None: ...
    def set_notify_hour(self, user_id: int, hour: int) -> None: ...
    def get(self, user_id: int) -> dict: ...
    def list_enabled(self) -> list[dict]: ...
    def set_last_notified(self, user_id: int, iso_ts: str) -> None: ...