from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class Workout:
    user_id: int
    activity: str
    date: date
    duration_min: Optional[float]
    distance_km: Optional[float]
    calories: Optional[int]
    notes: Optional[str]


    def validate(self) -> None:
        if not self.activity.strip():
            raise ValueError("Тип активности не может быть пустым")

        if self.duration_min is None and self.distance_km is None:
            raise ValueError("Нужно указать длительность или дистанцию")

        if self.duration_min is not None and self.duration_min <= 0:
            raise ValueError("Длительность должна быть > 0")

        if self.distance_km is not None and self.distance_km <= 0:
            raise ValueError("Дистанция должна быть > 0")

        if self.calories is not None and self.calories < 0:
            raise ValueError("Калории не могут быть отрицательными")
