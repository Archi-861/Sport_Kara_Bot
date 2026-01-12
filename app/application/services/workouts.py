from dataclasses import dataclass
from typing import Callable
from datetime import datetime
from app.application.dto.workouts import AddWorkoutDTO
from app.domain.models.workout import Workout
from app.application.ports.uow import UnitOfWork


UowFactory = Callable[[], UnitOfWork]


@dataclass
class WorkoutService:
    uow_factory: UowFactory

    def add_workout(self, tg_id: int, dto: AddWorkoutDTO) -> tuple[Workout, list[str]]:
        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            workout = Workout(
                user_id=user.id,
                activity=dto.activity,
                date=dto.date,
                duration_min=dto.duration_min,
                distance_km=dto.distance_km,
                calories=dto.calories,
                notes=dto.notes,
            )
            workout.validate()

            uow.workouts.add(workout)

            achieved_titles: list[str] = []

            goals = uow.goals.list_active_for_date(user.id, workout.date)
            for g in goals:
                agg = uow.workouts.aggregate(user.id, g.period_start, g.period_end, g.activity)

                if g.goal_type == "distance_km":
                    actual = float(agg["distance_km"])
                elif g.goal_type == "workouts_count":
                    actual = float(agg["workouts_count"])
                else:
                    continue

                if actual >= g.target_value:
                    uow.goals.mark_achieved(
                        g.id,
                        datetime.now().isoformat(timespec="seconds")
                    )
                    achieved_titles.append(g.title or f"Goal #{g.id}")

            uow.commit()

            return workout, achieved_titles
