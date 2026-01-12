from app.presentation.telegram.parsing.command_parser import parse_view_workouts
from app.presentation.telegram.formatters import format_workouts_list



_PERIOD_TITLE = {
    "day": "Тренировки за сегодня",
    "week": "Тренировки за последние 7 дней",
    "month": "Тренировки за текущий месяц",
    "year": "Тренировки за текущий год",
}


def register(bot, services):
    history_service = services["workout_history_service"]

    @bot.message_handler(commands=["view_workouts"])
    def cmd_view_workouts(m):
        try:
            args = parse_view_workouts(m.text)
            items = history_service.list_workouts(
                tg_id=m.from_user.id,
                period=args.period,
                activity=args.activity,
                limit=50,
            )

            title = _PERIOD_TITLE.get(args.period, "Тренировки")
            if args.activity:
                title += f" ({args.activity})"

            bot.send_message(m.chat.id, format_workouts_list(items, title))
        except Exception as e:
            bot.send_message(
                m.chat.id,
                "❌ " + str(e) + "\n"
                "Примеры:\n"
                "/view_workouts\n"
                "/view_workouts неделя\n"
                "/view_workouts бег\n"
                "/view_workouts месяц ходьба"
            )
