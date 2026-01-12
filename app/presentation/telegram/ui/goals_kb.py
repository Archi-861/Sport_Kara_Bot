from telebot import types



def goals_menu_kb() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("➕ Добавить цель", callback_data="goal:add"))
    kb.add(types.InlineKeyboardButton("📋 Мои цели", callback_data="goal:list"))
    kb.add(types.InlineKeyboardButton("🗑 Удалить цель", callback_data="goal:del"))
    return kb


def goal_type_kb() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.row(
        types.InlineKeyboardButton("🏃 Дистанция (км)", callback_data="goal:type:distance_km"),
        types.InlineKeyboardButton("🔁 Кол-во тренировок", callback_data="goal:type:workouts_count"),
    )
    kb.add(types.InlineKeyboardButton("Отмена", callback_data="goal:cancel"))
    return kb


def goal_period_kb() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.row(
        types.InlineKeyboardButton("Неделя", callback_data="goal:period:week"),
        types.InlineKeyboardButton("Месяц", callback_data="goal:period:month"),
    )
    kb.add(types.InlineKeyboardButton("Отмена", callback_data="goal:cancel"))
    return kb


def goal_activity_kb() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🌍 Все активности", callback_data="goal:act:all"))
    kb.row(
        types.InlineKeyboardButton("🏃 Бег", callback_data="goal:act:бег"),
        types.InlineKeyboardButton("🚶 Ходьба", callback_data="goal:act:ходьба"),
    )
    kb.row(
        types.InlineKeyboardButton("🚴 Велосипед", callback_data="goal:act:велосипед"),
        types.InlineKeyboardButton("🏊 Плавание", callback_data="goal:act:плавание"),
    )
    kb.row(
        types.InlineKeyboardButton("🏋️ Зал", callback_data="goal:act:зал"),
        types.InlineKeyboardButton("✍️ Другое", callback_data="goal:act:other"),
    )
    kb.add(types.InlineKeyboardButton("Отмена", callback_data="goal:cancel"))
    return kb
