from app.domain.models.workout import Workout


_PERIOD_TITLE = {
    "day": "Тренировки за сегодня",
    "week": "Тренировки за последние 7 дней",
    "month": "Тренировки за текущий месяц",
    "year": "Тренировки за текущий год",
}


def format_workouts_title(period: str, activity: str | None = None) -> str:
    title = _PERIOD_TITLE.get(period, "Тренировки")
    if activity:
        title += f" ({activity})"
    return title


def format_workout_added(workout: Workout, prefix: str = "✅ Добавил") -> str:
    lines = [f"{prefix}: {workout.activity} — {workout.date.isoformat()}"]
    if workout.distance_km is not None:
        lines.append(f"Дистанция: {workout.distance_km:.2f} км")
    if workout.duration_min is not None:
        lines.append(f"Время: {int(workout.duration_min)} мин")
    if workout.calories is not None:
        lines.append(f"Калории: {workout.calories}")
    if workout.notes:
        lines.append(f"Заметка: {workout.notes}")
    return "\n".join(lines)


def format_goals_achieved(titles: list[str]) -> str:
    return "🎉 Цель выполнена!\n" + "\n".join(f"• {t}" for t in titles)


def format_workouts_list(items: list[Workout], title: str) -> str:
    if not items:
        return f"📭 {title}\n\nТренировок нет."

    lines = [f"📋 {title}", ""]
    for i, w in enumerate(items, start=1):
        lines.append(f"{i}️⃣ {w.activity} — {w.date.isoformat()}")
        if w.distance_km is not None:
            lines.append(f"   • {w.distance_km:.2f} км")
        if w.duration_min is not None:
            lines.append(f"   • {int(w.duration_min)} мин")
        if w.calories is not None:
            lines.append(f"   • {w.calories} ккал")
        if w.notes:
            lines.append(f"   • {w.notes}")
        lines.append("")  # пустая строка между тренировками

    return "\n".join(lines).rstrip()



def _sign(n: float) -> str:
    return "+" if n > 0 else ("−" if n < 0 else "±")



def format_statistics(stats: dict) -> str:
    title = "📊 Статистика"
    if stats.get("activity"):
        title += f" ({stats['activity']})"

    df = stats["date_from"].isoformat()
    dt = stats["date_to"].isoformat()

    lines = [
        title,
        f"Период: {df} — {dt}",
        "",
        f"Тренировок: {stats['workouts_count']}",
        f"Дистанция: {stats['distance_km']:.2f} км",
        f"Время: {int(stats['duration_min'])} мин",
        f"Калории: {stats['calories']}",
        "",
        "Среднее за тренировку:",
        f"• дистанция: {stats['avg_distance']:.2f} км",
        f"• время: {int(stats['avg_duration'])} мин",
        f"• калории: {int(stats['avg_calories'])}",
    ]
    return "\n".join(lines)



def format_statistics_compare(payload: dict) -> str:
    cur = payload["current"]
    prev = payload["previous"]
    delta = payload["delta"]

    if prev is None or delta is None:
        return format_statistics(cur)

    title = "📊 Статистика"
    if cur["activity"]:
        title += f" ({cur['activity']})"

    cur_range = f"{cur['date_from'].isoformat()} — {cur['date_to'].isoformat()}"
    prev_range = f"{prev['date_from'].isoformat()} — {prev['date_to'].isoformat()}"

    lines = [
        title,
        "",
        f"Текущий период: {cur_range}",
        f"• тренировок: {cur['workouts_count']}",
        f"• дистанция: {cur['distance_km']:.2f} км",
        f"• время: {int(cur['duration_min'])} мин",
        f"• калории: {cur['calories']}",
        "",
        f"Предыдущий период: {prev_range}",
        f"• тренировок: {prev['workouts_count']}",
        f"• дистанция: {prev['distance_km']:.2f} км",
        f"• время: {int(prev['duration_min'])} мин",
        f"• калории: {prev['calories']}",
        "",
        "Δ Разница:",
        f"• тренировок: {_sign(delta['workouts_count'])}{abs(delta['workouts_count'])}",
        f"• дистанция: {_sign(delta['distance_km'])}{abs(delta['distance_km']):.2f} км",
        f"• время: {_sign(delta['duration_min'])}{abs(delta['duration_min']):.0f} мин",
        f"• калории: {_sign(delta['calories'])}{abs(delta['calories'])}",
    ]
    return "\n".join(lines)



def format_goals(items: list[dict]) -> str:
    if not items:
        return "Целей на текущий период нет.\nДобавить: /set_goal distance_km 50 month [бег]"

    lines = ["Твои цели", ""]
    for i, it in enumerate(items, start=1):
        g = it["goal"]
        actual = it["actual"]
        pct = it["percent"]

        if g.goal_type == "distance_km":
            actual_s = f"{actual:.2f} км"
            target_s = f"{g.target_value:.2f} км"
        else:
            actual_s = f"{int(actual)}"
            target_s = f"{int(g.target_value)}"

        status = "✅ выполнено" if g.is_achieved or it["reached"] else "⏳ в процессе"
        act = f", {g.activity}" if g.activity else ""
        period = f"{g.period_start.isoformat()} — {g.period_end.isoformat()}"

        title = g.title or f"{g.goal_type}{act}"
        lines.append(f"{i}) {title}")
        lines.append(f"   Период: {period}")
        lines.append(f"   Прогресс: {actual_s} / {target_s} ({pct}%) — {status}")
        lines.append("")
    return "\n".join(lines).rstrip()