from telebot import types

def workout_types_kb() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.row(
        types.InlineKeyboardButton("🏃 Бег", callback_data="wf:type:бег"),
        types.InlineKeyboardButton("🚶 Ходьба", callback_data="wf:type:ходьба"),
    )
    kb.row(
        types.InlineKeyboardButton("🚴 Велосипед", callback_data="wf:type:велосипед"),
        types.InlineKeyboardButton("🏊 Плавание", callback_data="wf:type:плавание"),
    )
    kb.row(
        types.InlineKeyboardButton("🏋️ Зал", callback_data="wf:type:зал"),
        types.InlineKeyboardButton("✍️ Другое", callback_data="wf:type:other"),
    )
    return kb

def workout_date_kb() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.row(
        types.InlineKeyboardButton("Сегодня", callback_data="wf:date:today"),
        types.InlineKeyboardButton("Вчера", callback_data="wf:date:yesterday"),
    )
    kb.add(types.InlineKeyboardButton("Другая дата (ввести)", callback_data="wf:date:custom"))
    kb.add(types.InlineKeyboardButton("Отмена", callback_data="wf:cancel"))
    return kb

def workout_metric_kb() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.row(
        types.InlineKeyboardButton("Дистанция (км)", callback_data="wf:metric:distance"),
        types.InlineKeyboardButton("Время (мин)", callback_data="wf:metric:duration"),
    )
    kb.add(types.InlineKeyboardButton("Отмена", callback_data="wf:cancel"))
    return kb

def skip_kb(action: str) -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("Пропустить", callback_data=f"wf:skip:{action}"))
    kb.add(types.InlineKeyboardButton("Отмена", callback_data="wf:cancel"))
    return kb


def workout_presets_kb() -> types.InlineKeyboardMarkup:
    kb = types.InlineKeyboardMarkup()
    kb.row(
        types.InlineKeyboardButton("🏃 Бег 5 км", callback_data="wf:preset:run5"),
        types.InlineKeyboardButton("🚶 Ходьба 30 мин", callback_data="wf:preset:walk30"),
    )
    kb.row(
        types.InlineKeyboardButton("🚴 Велосипед 10 км", callback_data="wf:preset:bike10"),
        types.InlineKeyboardButton("🏋️ Зал 60 мин", callback_data="wf:preset:gym60"),
    )
    kb.add(types.InlineKeyboardButton("✍️ Ввести вручную", callback_data="wf:preset:manual"))
    kb.add(types.InlineKeyboardButton("Отмена", callback_data="wf:cancel"))
    return kb