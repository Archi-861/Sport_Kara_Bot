from app.presentation.telegram.parsing.command_parser import parse_set_goal
from app.presentation.telegram.formatters import format_goals


def register(bot, services):
    goal_service = services["goal_service"]

    @bot.message_handler(commands=["set_goal"])
    def cmd_set_goal(m):
        try:
            dto = parse_set_goal(m.text)
            goal_id = goal_service.set_goal(m.from_user.id, dto)
            bot.send_message(m.chat.id, f"Цель добавлена (id={goal_id}).\nПосмотреть: /view_goals")
        except Exception as e:
            bot.send_message(
                m.chat.id,
                "❌ " + str(e) + "\n"
                "Примеры:\n"
                "/set_goal distance_km 50 month\n"
                "/set_goal distance_km 30 month бег\n"
                "/set_goal workouts_count 3 week\n"
                "/set_goal workouts_count 4 week ходьба"
            )

    @bot.message_handler(commands=["view_goals"])
    def cmd_view_goals(m):
        try:
            items = goal_service.view_goals(m.from_user.id)
            bot.send_message(m.chat.id, format_goals(items))
        except Exception as e:
            bot.send_message(m.chat.id, "❌ " + str(e))
