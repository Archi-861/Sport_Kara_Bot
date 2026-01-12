from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any
from app.presentation.telegram.ui.goals_kb import (
    goals_menu_kb,
    goal_type_kb,
    goal_period_kb,
    goal_activity_kb,
)
from app.presentation.telegram.ui.keyboards import main_menu_kb
from app.presentation.telegram.formatters import format_goals


_state: Dict[tuple[int, int], Dict[str, Any]] = {}


@dataclass
class _Ctx:
    chat_id: int
    user_id: int


def _key(ctx: _Ctx) -> tuple[int, int]:
    return (ctx.chat_id, ctx.user_id)


def _reset(ctx: _Ctx) -> None:
    _state.pop(_key(ctx), None)


def _get(ctx: _Ctx) -> Dict[str, Any]:
    return _state.setdefault(_key(ctx), {})


def register(bot, services):
    goal_service = services["goal_service"]


    def show_goals_menu(chat_id: int):
        bot.send_message(chat_id, "🎯 Цели — выбери действие:", reply_markup=goals_menu_kb())

    services["_show_goals_menu"] = show_goals_menu

    @bot.callback_query_handler(func=lambda c: (c.data or "").startswith("goal:"))
    def on_goal_callback(call):
        ctx = _Ctx(chat_id=call.message.chat.id, user_id=call.from_user.id)
        data = call.data or ""

        try:
            if data == "goal:cancel":
                _reset(ctx)
                bot.send_message(ctx.chat_id, "Ок, отменил ✅", reply_markup=main_menu_kb())
                bot.answer_callback_query(call.id)
                return

            if data == "goal:list":
                items = goal_service.view_goals(ctx.user_id)
                bot.send_message(ctx.chat_id, format_goals(items), reply_markup=main_menu_kb())
                bot.answer_callback_query(call.id)
                return

            if data == "goal:del":
                goals = goal_service.list_goals_for_delete(ctx.user_id)
                if not goals:
                    bot.send_message(ctx.chat_id, "Целей нет.", reply_markup=main_menu_kb())
                    bot.answer_callback_query(call.id)
                    return

                from telebot import types
                kb = types.InlineKeyboardMarkup()
                for g in goals:
                    title = g["title"]
                    kb.add(types.InlineKeyboardButton(f"❌ {title}", callback_data=f"goal:del_id:{g['id']}"))
                kb.add(types.InlineKeyboardButton("Отмена", callback_data="goal:cancel"))

                bot.send_message(ctx.chat_id, "Выбери цель для удаления:", reply_markup=kb)
                bot.answer_callback_query(call.id)
                return

            if data.startswith("goal:del_id:"):
                goal_id = int(data.split(":")[-1])
                goal_service.delete_goal(ctx.user_id, goal_id)
                bot.send_message(ctx.chat_id, "✅ Цель удалена.", reply_markup=main_menu_kb())
                bot.answer_callback_query(call.id)
                return

            if data == "goal:add":
                _reset(ctx)
                bot.send_message(ctx.chat_id, "Выбери тип цели:", reply_markup=goal_type_kb())
                bot.answer_callback_query(call.id)
                return

            if data.startswith("goal:type:"):
                st = _get(ctx)
                st["goal_type"] = data.split(":")[-1]
                bot.send_message(ctx.chat_id, "Выбери период:", reply_markup=goal_period_kb())
                bot.answer_callback_query(call.id)
                return

            if data.startswith("goal:period:"):
                st = _get(ctx)
                st["period"] = data.split(":")[-1]
                st["await"] = "value"

                if st["goal_type"] == "distance_km":
                    bot.send_message(ctx.chat_id, "Введи цель по дистанции (км), например 50:")
                else:
                    bot.send_message(ctx.chat_id, "Введи цель по количеству тренировок, например 10:")

                bot.answer_callback_query(call.id)
                bot.register_next_step_handler(call.message, _step_goal_value, bot, goal_service)
                return

            if data.startswith("goal:act:"):
                st = _get(ctx)
                act = data.split(":")[-1]
                if act == "all":
                    st["activity"] = None
                    _finish_goal(bot, goal_service, ctx)
                    bot.answer_callback_query(call.id)
                    return
                if act == "other":
                    st["await"] = "custom_activity"
                    bot.send_message(ctx.chat_id, "Введи свой тип активности (например: йога):")
                    bot.answer_callback_query(call.id)
                    bot.register_next_step_handler(call.message, _step_custom_activity, bot, goal_service)
                    return

                st["activity"] = act
                _finish_goal(bot, goal_service, ctx)
                bot.answer_callback_query(call.id)
                return

            bot.answer_callback_query(call.id, "Неизвестное действие")

        except Exception as e:
            bot.answer_callback_query(call.id, "Ошибка")
            bot.send_message(ctx.chat_id, "❌ " + str(e), reply_markup=main_menu_kb())


    def _step_goal_value(m, bot_, goal_service_):
        ctx = _Ctx(chat_id=m.chat.id, user_id=m.from_user.id)
        st = _get(ctx)

        raw = (m.text or "").strip().replace(",", ".")
        if not raw:
            bot_.send_message(ctx.chat_id, "Введи число:")
            bot_.register_next_step_handler(m, _step_goal_value, bot_, goal_service_)
            return

        try:
            if st.get("goal_type") == "distance_km":
                val = float(raw)
                if val <= 0:
                    raise ValueError()
                st["target_value"] = float(val)
            else:
                val = int(float(raw))
                if val <= 0:
                    raise ValueError()
                st["target_value"] = float(val)
        except ValueError:
            bot_.send_message(ctx.chat_id, "❌ Неверное число. Попробуй ещё раз:")
            bot_.register_next_step_handler(m, _step_goal_value, bot_, goal_service_)
            return

        bot_.send_message(ctx.chat_id, "По какой активности?", reply_markup=goal_activity_kb())

    def _step_custom_activity(m, bot_, goal_service_):
        ctx = _Ctx(chat_id=m.chat.id, user_id=m.from_user.id)
        st = _get(ctx)

        act = (m.text or "").strip().lower()
        if not act:
            bot_.send_message(ctx.chat_id, "Пусто. Введи тип активности:")
            bot_.register_next_step_handler(m, _step_custom_activity, bot_, goal_service_)
            return

        st["activity"] = act
        _finish_goal(bot_, goal_service_, ctx)

    def _finish_goal(bot_, goal_service_, ctx: _Ctx):
        st = _get(ctx)

        goal_id = goal_service_.create_goal(
            tg_id=ctx.user_id,
            goal_type=st["goal_type"],
            target_value=st["target_value"],
            period=st["period"],
            activity=st.get("activity"),
        )

        bot_.send_message(ctx.chat_id, f"✅ Цель создана (id={goal_id}).", reply_markup=main_menu_kb())

        items = goal_service_.view_goals(ctx.user_id)
        bot_.send_message(ctx.chat_id, format_goals(items), reply_markup=main_menu_kb())

        _reset(ctx)
