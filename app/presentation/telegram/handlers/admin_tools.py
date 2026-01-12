def register(bot, services):
    goal_service = services["goal_service"]

    @bot.message_handler(commands=["delete_goals"])
    def cmd_delete_goals(m):
        try:
            deleted = goal_service.delete_goals_current_period(m.from_user.id, "week")
            bot.send_message(m.chat.id, f"🧹 Удалено целей за неделю: {deleted}")
        except Exception as e:
            bot.send_message(m.chat.id, "❌ " + str(e))