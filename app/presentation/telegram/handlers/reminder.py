def register(bot, services):
    reminder_service = services["reminder_service"]

    @bot.message_handler(commands=["reminder"])
    def cmd_reminder(m):
        try:
            parts = m.text.split()
            if len(parts) == 1:
                bot.send_message(
                    m.chat.id,
                    "Формат:\n"
                    "/reminder on [days]\n"
                    "/reminder off\n"
                    "/reminder status\n"
                    "/reminder hour <0..23>"
                )
                return

            action = parts[1].lower()

            if action == "on":
                days = int(parts[2]) if len(parts) >= 3 else 2
                if days < 0:
                    raise ValueError("days должно быть >= 0")
                reminder_service.enable(m.from_user.id, days)
                bot.send_message(m.chat.id, f"✅ Напоминания включены. Порог неактивности: {days} дн.")
                return

            if action == "off":
                reminder_service.disable(m.from_user.id)
                bot.send_message(m.chat.id, "✅ Напоминания выключены.")
                return

            if action == "hour":
                if len(parts) < 3:
                    raise ValueError("Формат: /reminder hour 19")
                hour = int(parts[2])
                reminder_service.set_hour(m.from_user.id, hour)
                bot.send_message(m.chat.id, f"✅ Час уведомлений: {hour}:00")
                return

            if action == "status":
                st = reminder_service.status(m.from_user.id)
                enabled = "включены" if st.get("is_enabled") else "выключены"
                days = st.get("inactivity_days", 2)
                hour = st.get("notify_hour", 19)
                bot.send_message(m.chat.id, f"ℹ️ Напоминания {enabled}\nПорог: {days} дн.\nЧас: {hour}:00")
                return

            bot.send_message(m.chat.id, "Не понял. /reminder on [days] | /reminder off | /reminder status | /reminder hour <0..23>")

        except Exception as e:
            bot.send_message(m.chat.id, "❌ " + str(e))