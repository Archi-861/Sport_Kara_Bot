from dataclasses import dataclass
from datetime import date, timedelta
from typing import Callable
from app.application.dto.goals import SetGoalDTO
from app.application.ports.uow import UnitOfWork
from app.domain.models.goal import Goal

UowFactory = Callable[[], UnitOfWork]


@dataclass
class GoalService:
    uow_factory: UowFactory

    def set_goal(self, tg_id: int, dto: SetGoalDTO) -> int:
        today = date.today()
        period_start, period_end = self._goal_range(today, dto.period)
        title = self._title(dto)

        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            if uow.goals.exists_active(
                user_id=user.id,
                goal_type=dto.goal_type,
                activity=dto.activity,
                period=dto.period,
                period_start=period_start,
                period_end=period_end,
                target_value=dto.target_value,
            ):
                raise ValueError("Такая цель уже существует на текущий период. Посмотреть: /view_goals")

            goal_id = uow.goals.add(
                user_id=user.id,
                goal_type=dto.goal_type,
                activity=dto.activity,
                period=dto.period,
                period_start=period_start,
                period_end=period_end,
                target_value=dto.target_value,
                title=title,
            )
            uow.commit()
            return goal_id

    def view_goals(self, tg_id: int) -> list[dict]:
        today = date.today()

        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            goals = uow.goals.list_active_for_date(user.id, today)

            result: list[dict] = []
            for g in goals:
                actual = self._actual_for_goal(uow, user.id, g)
                remaining = max(0.0, float(g.target_value) - float(actual))

                result.append({
                    "goal": g,
                    "actual": actual,
                    "percent": g.progress_percent(actual),
                    "reached": g.is_reached(actual),
                    "remaining": remaining,
                })
            return result



    def _actual_for_goal(self, uow: UnitOfWork, user_id: int, goal: Goal) -> float:
        agg = uow.workouts.aggregate(user_id, goal.period_start, goal.period_end, goal.activity)
        if goal.goal_type == "distance_km":
            return float(agg["distance_km"])
        if goal.goal_type == "workouts_count":
            return float(agg["workouts_count"])
        return 0.0


    def _goal_range(self, today: date, period: str) -> tuple[date, date]:
        if period == "week":
            return today - timedelta(days=6), today

        if period == "month":
            start = today.replace(day=1)
            next_month = (today.replace(day=28) + timedelta(days=4)).replace(day=1)
            end = next_month - timedelta(days=1)
            return start, end

        raise ValueError("period должен быть week или month")


    def _title(self, dto: SetGoalDTO) -> str:
        if dto.goal_type == "distance_km":
            unit = "км"
        else:
            unit = "тренировок"

        period_word = "неделю" if dto.period == "week" else "месяц"
        act = f" ({dto.activity})" if dto.activity else ""

        return f"{dto.target_value:g} {unit} за {period_word}{act}"


    def delete_goals_current_period(self, tg_id: int, period: str = "week") -> int:
        today = date.today()
        ps, pe = self._goal_range(today, period)

        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            deleted = uow.goals.delete_for_period(user.id, ps, pe)
            uow.commit()
            return deleted


    def create_goal(self, tg_id: int, goal_type: str, target_value: float, period: str, activity: str | None) -> int:
        today = date.today()
        period_start, period_end = self._goal_range(today, period)

        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            goal_id = uow.goals.add_goal(
                user_id=user.id,
                goal_type=goal_type,
                target_value=target_value,
                period=period,
                period_start=period_start,
                period_end=period_end,
                activity=activity,
                title=None,
            )
            uow.commit()
            return goal_id


    def list_goals_for_delete(self, tg_id: int) -> list[dict]:
        today = date.today()
        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            goals = uow.goals.list_for_date(user.id, today)
            result = []
            for g in goals:
                title = g.title or f"{g.goal_type}" + (f" ({g.activity})" if g.activity else "")
                result.append({"id": g.id, "title": title})
            return result


    def delete_goal(self, tg_id: int, goal_id: int) -> None:
        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            deleted = uow.goals.delete(user_id=user.id, goal_id=goal_id)
            if deleted == 0:
                raise ValueError("Цель не найдена.")
            uow.commit()