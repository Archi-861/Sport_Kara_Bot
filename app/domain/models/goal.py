from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class Goal:
    id: int
    user_id: int
    goal_type: str
    activity: Optional[str]
    period: str
    period_start: date
    period_end: date
    target_value: float
    is_achieved: bool
    achieved_at: Optional[str]
    title: Optional[str] = None


    def is_reached(self, actual: float) -> bool:
        return actual >= self.target_value


    def progress_percent(self, actual: float) -> int:
        if self.target_value <= 0:
            return 0
        pct = int((actual / self.target_value) * 100)
        return min(100, max(0, pct))
