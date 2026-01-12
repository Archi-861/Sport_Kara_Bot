from telebot import types



def main_menu_kb() -> types.ReplyKeyboardMarkup:
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("➕ Тренировка", "📋 История")
    kb.row("📊 Статистика", "🎯 Цели")
    kb.row("⏰ Напоминания", "📤 Экспорт")
    kb.row("❓ Помощь")
    return kb


def stats_period_kb() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("Неделя", callback_data="stats:week"))
    kb.add(types.InlineKeyboardButton("Месяц", callback_data="stats:month"))
    return kb


def history_period_kb() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("Неделя", callback_data="history:week"))
    kb.add(types.InlineKeyboardButton("Месяц", callback_data="history:month"))
    return kb


def reminders_kb() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("Включить (2 дня)", callback_data="rem:on:2"))
    kb.add(types.InlineKeyboardButton("Выключить", callback_data="rem:off"))
    kb.add(types.InlineKeyboardButton("Статус", callback_data="rem:status"))
    return kb


def export_kb() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.row(
        types.InlineKeyboardButton("CSV", callback_data="export:csv"),
        types.InlineKeyboardButton("JSON", callback_data="export:json"),
    )
    return kb