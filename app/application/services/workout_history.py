from dataclasses import dataclass
from datetime import date, timedelta
from typing import Callable
from app.application.ports.uow import UnitOfWork
from app.domain.models.workout import Workout


UowFactory = Callable[[], UnitOfWork]


@dataclass
class WorkoutHistoryService:
    uow_factory: UowFactory

    def list_workouts(self, tg_id: int, period: str, activity: str | None, limit: int = 50) -> list[Workout]:
        today = date.today()
        date_from, date_to = self._calc_range(today, period)

        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            return uow.workouts.list(
                user_id=user.id,
                date_from=date_from,
                date_to=date_to,
                activity=activity,
                limit=limit,
            )

    def _calc_range(self, today: date, period: str) -> tuple[date, date]:
        if period == "day":
            return today, today
        if period == "week":
            return today - timedelta(days=6), today
        if period == "month":
            start = today.replace(day=1)
            return start, today
        if period == "year":
            start = today.replace(month=1, day=1)
            return start, today
        raise ValueError("Неизвестный период")
