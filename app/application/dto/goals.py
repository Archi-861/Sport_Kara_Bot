from dataclasses import dataclass
from typing import Optional



@dataclass
class SetGoalDTO:
    goal_type: str
    target_value: float
    period: str
    activity: Optional[str] = None
