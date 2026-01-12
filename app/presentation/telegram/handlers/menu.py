from app.presentation.telegram.ui.keyboards import export_kb
from app.presentation.telegram.ui.keyboards import (stats_period_kb, history_period_kb, reminders_kb, main_menu_kb)
from app.presentation.telegram.ui.workout_flow_kb import workout_presets_kb



def register(bot, services):
    goal_service = services["goal_service"]


    @bot.message_handler(func=lambda m: m.text == "📊 Статистика")
    def menu_stats(m):
        bot.send_message(m.chat.id, "Выбери период:", reply_markup=stats_period_kb())


    @bot.message_handler(func=lambda m: m.text == "📋 История")
    def menu_history(m):
        bot.send_message(m.chat.id, "Выбери период:", reply_markup=history_period_kb())


    @bot.message_handler(func=lambda m: m.text == "📤 Экспорт")
    def menu_export(m):
        bot.send_message(m.chat.id, "Выбери формат экспорта:", reply_markup=export_kb())


    @bot.message_handler(func=lambda m: m.text == "🎯 Цели")
    def menu_goals(m):
        services["_show_goals_menu"](m.chat.id)


    @bot.message_handler(func=lambda m: m.text == "⏰ Напоминания")
    def menu_reminders(m):
        bot.send_message(m.chat.id, "Напоминания:", reply_markup=reminders_kb())


    @bot.message_handler(func=lambda m: m.text == "❓ Помощь")
    def menu_help(m):
        bot.send_message(
            m.chat.id,
            "Команды:\n"
            "/add_workout ...\n"
            "/view_workouts ...\n"
            "/statistics ...\n"
            "/set_goal ...\n"
            "/view_goals\n"
            "/reminder on/off/status/hour\n",
            reply_markup=main_menu_kb(),
        )


    @bot.message_handler(func=lambda m: m.text == "➕ Тренировка")
    def menu_add_workout(m):
        bot.send_message(m.chat.id, "Быстро добавить или ввести вручную:", reply_markup=workout_presets_kb())