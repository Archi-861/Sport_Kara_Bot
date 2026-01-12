import io
from datetime import date, timedelta
from app.presentation.telegram.formatters import (format_workouts_list, format_statistics_compare)



def register(bot, services):
    history_service = services["workout_history_service"]
    stats_service = services["statistics_service"]
    reminder_service = services["reminder_service"]
    export_service = services["export_service"]


    def _range_for(period: str):
        today = date.today()
        if period == "week":
            return today - timedelta(days=6), today
        if period == "month":
            return today.replace(day=1), today
        return today - timedelta(days=6), today


    @bot.callback_query_handler(func=lambda c: (c.data or "").startswith(("stats:", "history:", "rem:", "export:")))
    def on_callback(call):
        try:
            data = call.data or ""

            if data.startswith("export:"):
                fmt = data.split(":", 1)[1]

                if fmt == "csv":
                    filename, bytes_data = export_service.export_csv_bytes(call.from_user.id)
                elif fmt == "json":
                    filename, bytes_data = export_service.export_json_bytes(call.from_user.id)
                else:
                    bot.answer_callback_query(call.id, "Неизвестный формат")
                    return

                bio = io.BytesIO(bytes_data)
                bio.name = filename
                bio.seek(0)

                bot.send_document(call.message.chat.id, bio, caption=f"✅ Экспорт: {filename}")
                bot.answer_callback_query(call.id)
                return

            if data.startswith("stats:"):
                period = data.split(":", 1)[1]
                payload = stats_service.get_stats_with_compare(call.from_user.id, period, None)
                bot.send_message(call.message.chat.id, format_statistics_compare(payload))
                bot.answer_callback_query(call.id)
                return

            if data.startswith("history:"):
                period = data.split(":", 1)[1]

                items = history_service.list_workouts(
                    tg_id=call.from_user.id,
                    period=period,
                    activity=None,
                    limit=50,
                )

                title = "История за неделю" if period == "week" else "История за месяц"
                bot.send_message(call.message.chat.id, format_workouts_list(items, title))
                bot.answer_callback_query(call.id)
                return

            if data.startswith("rem:on:"):
                days = int(data.split(":")[-1])
                reminder_service.enable(call.from_user.id, days)
                bot.send_message(call.message.chat.id, f"✅ Напоминания включены. Порог: {days} дн.")
                bot.answer_callback_query(call.id)
                return

            if data == "rem:off":
                reminder_service.disable(call.from_user.id)
                bot.send_message(call.message.chat.id, "✅ Напоминания выключены.")
                bot.answer_callback_query(call.id)
                return

            if data == "rem:status":
                st = reminder_service.status(call.from_user.id)
                enabled = "включены" if st.get("is_enabled") else "выключены"
                days = st.get("inactivity_days", 2)
                hour = st.get("notify_hour", 19)
                bot.send_message(call.message.chat.id, f"ℹ️ Напоминания {enabled}\nПорог: {days} дн.\nЧас: {hour}:00")
                bot.answer_callback_query(call.id)
                return

            bot.answer_callback_query(call.id, "Неизвестное действие")

        except Exception as e:
            bot.answer_callback_query(call.id, "Ошибка")
            bot.send_message(call.message.chat.id, "❌ " + str(e))