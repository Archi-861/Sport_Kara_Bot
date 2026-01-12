from dataclasses import dataclass
from datetime import date
from typing import Optional



@dataclass
class AddWorkoutDTO:
    activity: str
    date: date
    duration_min: Optional[float] = None
    distance_km: Optional[float] = None
    calories: Optional[int] = None
    notes: Optional[str] = None
