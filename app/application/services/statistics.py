from dataclasses import dataclass
from datetime import date, timedelta
from typing import Callable
from app.application.ports.uow import UnitOfWork


UowFactory = Callable[[], UnitOfWork]


@dataclass
class StatisticsService:
    uow_factory: UowFactory

    def get_stats(self, tg_id: int, period: str, activity: str | None) -> dict:
        today = date.today()
        cur_from, cur_to = self._calc_range(today, period)

        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            cur = uow.workouts.aggregate(user.id, cur_from, cur_to, activity)

        return self._enrich(cur, period, activity, cur_from, cur_to)


    def get_stats_with_compare(self, tg_id: int, period: str, activity: str | None) -> dict:

        if period not in ("week", "month"):
            return {"current": self.get_stats(tg_id, period, activity), "previous": None, "delta": None}

        today = date.today()
        cur_from, cur_to = self._calc_range(today, period)
        prev_from, prev_to = self._prev_range(cur_from, cur_to, period)

        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            cur_raw = uow.workouts.aggregate(user.id, cur_from, cur_to, activity)
            prev_raw = uow.workouts.aggregate(user.id, prev_from, prev_to, activity)

        current = self._enrich(cur_raw, period, activity, cur_from, cur_to)
        previous = self._enrich(prev_raw, period, activity, prev_from, prev_to)

        delta = {
            "workouts_count": current["workouts_count"] - previous["workouts_count"],
            "distance_km": current["distance_km"] - previous["distance_km"],
            "duration_min": current["duration_min"] - previous["duration_min"],
            "calories": current["calories"] - previous["calories"],
        }

        return {"current": current, "previous": previous, "delta": delta}


    def _enrich(self, agg: dict, period: str, activity: str | None, date_from: date, date_to: date) -> dict:
        cnt = int(agg["workouts_count"])
        dist = float(agg["distance_km"])
        dur = float(agg["duration_min"])
        cal = int(agg["calories"])

        return {
            "period": period,
            "activity": activity,
            "date_from": date_from,
            "date_to": date_to,
            "workouts_count": cnt,
            "distance_km": dist,
            "duration_min": dur,
            "calories": cal,
            "avg_distance": (dist / cnt) if cnt else 0.0,
            "avg_duration": (dur / cnt) if cnt else 0.0,
            "avg_calories": (cal / cnt) if cnt else 0.0,
        }


    def _calc_range(self, today: date, period: str) -> tuple[date, date]:
        if period == "day":
            return today, today
        if period == "week":
            return today - timedelta(days=6), today
        if period == "month":
            return today.replace(day=1), today
        if period == "year":
            return today.replace(month=1, day=1), today
        raise ValueError("Неизвестный период")


    def _prev_range(self, cur_from: date, cur_to: date, period: str) -> tuple[date, date]:
        if period == "week":
            prev_to = cur_from - timedelta(days=1)
            prev_from = prev_to - timedelta(days=6)
            return prev_from, prev_to

        if period == "month":
            first_cur_month = cur_from
            last_prev_month = first_cur_month - timedelta(days=1)
            first_prev_month = last_prev_month.replace(day=1)
            return first_prev_month, last_prev_month

        raise ValueError("Сравнение доступно только для week/month")
