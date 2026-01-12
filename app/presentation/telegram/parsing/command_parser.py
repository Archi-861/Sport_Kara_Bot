import re
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from app.application.dto.workouts import AddWorkoutDTO
from app.application.dto.goals import SetGoalDTO


DIST_RE = re.compile(r"^(\d+(?:\.\d+)?)(км|km|м)$", re.IGNORECASE)
MIN_RE = re.compile(r"^(\d+(?:\.\d+)?)(мин|m)$", re.IGNORECASE)
HM_RE = re.compile(r"^(\d{1,2}):(\d{2})$")


def parse_add_workout(text: str) -> AddWorkoutDTO:
    tokens = re.findall(r'"[^"]*"|\S+', text)
    if len(tokens) < 4:
        raise ValueError('Формат: /add_workout тип YYYY-MM-DD 5км|30мин [калории] ["заметка"]')

    _, activity, date_str, metric, *rest = tokens

    try:
        d = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Дата должна быть в формате YYYY-MM-DD")

    duration_min = None
    distance_km = None

    m = DIST_RE.match(metric)
    if m:
        val = float(m.group(1))
        unit = m.group(2).lower()
        distance_km = val if unit in ("км", "km") else val / 1000.0
    else:
        m = MIN_RE.match(metric)
        if m:
            duration_min = float(m.group(1))
        else:
            m = HM_RE.match(metric)
            if m:
                h = int(m.group(1))
                mm = int(m.group(2))
                duration_min = h * 60 + mm
            else:
                raise ValueError('Метрика: 5км / 5000м / 30мин / 01:30')

    calories = None
    notes = None

    if rest and rest[0].isdigit():
        calories = int(rest[0])
        rest = rest[1:]

    if rest:
        notes = rest[0].strip('"')

    return AddWorkoutDTO(
        activity=activity,
        date=d,
        duration_min=duration_min,
        distance_km=distance_km,
        calories=calories,
        notes=notes,
    )

@dataclass
class ViewWorkoutsArgs:
    period: str
    activity: Optional[str] = None

_PERIOD_MAP = {
    "день": "day",
    "day": "day",
    "неделя": "week",
    "week": "week",
    "месяц": "month",
    "month": "month",
    "год": "year",
    "year": "year",
}

def parse_view_workouts(text: str) -> ViewWorkoutsArgs:
    tokens = text.split()
    args = tokens[1:]

    period = "week"
    activity = None

    if not args:
        return ViewWorkoutsArgs(period=period, activity=activity)

    if len(args) == 1:
        t = args[0].lower()
        if t in _PERIOD_MAP:
            period = _PERIOD_MAP[t]
        else:
            activity = args[0]
        return ViewWorkoutsArgs(period=period, activity=activity)

    first = args[0].lower()
    if first in _PERIOD_MAP:
        period = _PERIOD_MAP[first]
        activity = args[1]
    else:
        activity = args[0]
    return ViewWorkoutsArgs(period=period, activity=activity)



@dataclass
class StatisticsArgs:
    period: str
    activity: Optional[str] = None

def parse_statistics(text: str) -> StatisticsArgs:
    tokens = text.split()
    args = tokens[1:]

    period = "week"
    activity = None

    if not args:
        return StatisticsArgs(period=period, activity=activity)

    if len(args) == 1:
        t = args[0].lower()
        if t in _PERIOD_MAP:
            period = _PERIOD_MAP[t]
        else:
            activity = args[0]
        return StatisticsArgs(period=period, activity=activity)

    first = args[0].lower()
    if first in _PERIOD_MAP:
        period = _PERIOD_MAP[first]
        activity = args[1]
    else:
        activity = args[0]

    return StatisticsArgs(period=period, activity=activity)


def parse_set_goal(text: str) -> SetGoalDTO:
    tokens = text.split()
    if len(tokens) < 4:
        raise ValueError("Формат: /set_goal distance_km 50 month [бег] | /set_goal workouts_count 3 week")

    _, goal_type, value_str, period_token, *rest = tokens

    goal_type = goal_type.lower()
    if goal_type not in ("distance_km", "workouts_count"):
        raise ValueError("goal_type: distance_km или workouts_count")

    period_token = period_token.lower()
    period_map = {"неделя": "week", "week": "week", "месяц": "month", "month": "month"}
    if period_token not in period_map:
        raise ValueError("period: week/неделя или month/месяц")

    try:
        value = float(value_str.replace(",", "."))
    except ValueError:
        raise ValueError("Значение цели должно быть числом")

    if value <= 0:
        raise ValueError("Значение цели должно быть > 0")

    activity = rest[0] if rest else None

    return SetGoalDTO(
        goal_type=goal_type,
        target_value=value,
        period=period_map[period_token],
        activity=activity,
    )