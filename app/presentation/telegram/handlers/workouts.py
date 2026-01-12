from app.presentation.telegram.parsing.command_parser import parse_add_workout
from app.presentation.telegram.formatters import format_workout_added, format_goals_achieved


def register(bot, services):
    workout_service = services["workout_service"]

    @bot.message_handler(commands=["add_workout"])
    def cmd_add_workout(m):
        try:
            dto = parse_add_workout(m.text)

            workout, achieved = workout_service.add_workout(m.from_user.id, dto)

            bot.send_message(m.chat.id, format_workout_added(workout, prefix="✅ Добавил"))

            if achieved:
                bot.send_message(m.chat.id, format_goals_achieved(achieved))

        except Exception as e:
            bot.send_message(
                m.chat.id,
                "❌ " + str(e) + "\n"
                'Пример: /add_workout бег 2026-01-12 5км 300 "утром"'
            )