from __future__ import annotations
from datetime import date, timedelta
from dataclasses import dataclass
from typing import Dict, Any
from app.application.dto.workouts import AddWorkoutDTO
from app.presentation.telegram.ui.workout_flow_kb import (
    workout_types_kb,
    workout_date_kb,
    workout_metric_kb,
    skip_kb,
)
from app.presentation.telegram.ui.keyboards import main_menu_kb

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


def start_flow(bot, ctx: _Ctx) -> None:
    _reset(ctx)
    bot.send_message(ctx.chat_id, "Выбери тип тренировки:", reply_markup=workout_types_kb())


def register(bot, services):
    workout_service = services["workout_service"]


    @bot.callback_query_handler(func=lambda c: (c.data or "").startswith("wf:"))
    def wf_callbacks(call):
        ctx = _Ctx(chat_id=call.message.chat.id, user_id=call.from_user.id)
        data = call.data or ""

        try:
            if data == "wf:cancel":
                _reset(ctx)
                bot.send_message(ctx.chat_id, "Ок, отменил ✅", reply_markup=main_menu_kb())
                bot.answer_callback_query(call.id)
                return

            if data.startswith("wf:preset:"):
                preset = data.split(":", 2)[2]

                if preset == "manual":
                    start_flow(bot, ctx)
                    bot.answer_callback_query(call.id)
                    return

                today = date.today()

                if preset == "run5":
                    dto = AddWorkoutDTO(activity="бег", date=today, distance_km=5.0, duration_min=None, calories=None,
                                        notes=None)
                elif preset == "walk30":
                    dto = AddWorkoutDTO(activity="ходьба", date=today, distance_km=None, duration_min=30.0,
                                        calories=None, notes=None)
                elif preset == "bike10":
                    dto = AddWorkoutDTO(activity="велосипед", date=today, distance_km=10.0, duration_min=None,
                                        calories=None, notes=None)
                elif preset == "gym60":
                    dto = AddWorkoutDTO(activity="зал", date=today, distance_km=None, duration_min=60.0, calories=None,
                                        notes=None)
                else:
                    bot.answer_callback_query(call.id, "Неизвестный шаблон")
                    return

                workout, achieved = workout_service.add_workout(ctx.user_id, dto)

                parts = [f"✅ Добавил: {workout.activity} — {workout.date.isoformat()}"]
                if workout.distance_km is not None:
                    parts.append(f"Дистанция: {workout.distance_km:.2f} км")
                if workout.duration_min is not None:
                    parts.append(f"Время: {int(workout.duration_min)} мин")
                if workout.calories is not None:
                    parts.append(f"Калории: {workout.calories}")
                if workout.notes:
                    parts.append(f"Заметка: {workout.notes}")

                bot.send_message(ctx.chat_id, "\n".join(parts), reply_markup=main_menu_kb())

                if achieved:
                    bot.send_message(
                        ctx.chat_id,
                        "🎉 Цель выполнена!\n" + "\n".join(f"• {t}" for t in achieved),
                        reply_markup=main_menu_kb(),
                    )

                _reset(ctx)
                bot.answer_callback_query(call.id)
                return

            if data.startswith("wf:type:"):
                value = data.split(":", 2)[2]
                st = _get(ctx)
                if value == "other":
                    st["awaiting"] = "custom_activity"
                    bot.send_message(ctx.chat_id, "Введи свой тип активности (например: йога):")
                    bot.answer_callback_query(call.id)
                    bot.register_next_step_handler(call.message, _step_custom_activity, bot)
                    return

                st["activity"] = value
                bot.send_message(ctx.chat_id, "Выбери дату:", reply_markup=workout_date_kb())
                bot.answer_callback_query(call.id)
                return

            if data.startswith("wf:date:"):
                value = data.split(":", 2)[2]
                st = _get(ctx)

                if value == "today":
                    st["date"] = date.today()
                elif value == "yesterday":
                    st["date"] = date.today() - timedelta(days=1)
                elif value == "custom":
                    st["awaiting"] = "custom_date"
                    bot.send_message(ctx.chat_id, "Введи дату в формате YYYY-MM-DD (например 2026-01-12):")
                    bot.answer_callback_query(call.id)
                    bot.register_next_step_handler(call.message, _step_custom_date, bot)
                    return

                bot.send_message(ctx.chat_id, "Что будем вводить?", reply_markup=workout_metric_kb())
                bot.answer_callback_query(call.id)
                return

            if data.startswith("wf:metric:"):
                value = data.split(":", 2)[2]
                st = _get(ctx)
                st["metric"] = value

                if value == "distance":
                    st["awaiting"] = "distance"
                    bot.send_message(ctx.chat_id, "Введи дистанцию в км (например 5 или 3.5):")
                    bot.answer_callback_query(call.id)
                    bot.register_next_step_handler(call.message, _step_distance, bot)
                    return

                if value == "duration":
                    st["awaiting"] = "duration"
                    bot.send_message(ctx.chat_id, "Введи длительность в минутах (например 30):")
                    bot.answer_callback_query(call.id)
                    bot.register_next_step_handler(call.message, _step_duration, bot)
                    return

            if data.startswith("wf:skip:"):
                what = data.split(":", 2)[2]
                st = _get(ctx)

                if what == "calories":
                    st["calories"] = None
                    st["awaiting"] = "notes"
                    bot.send_message(ctx.chat_id, "Заметка? (можно пропустить)", reply_markup=skip_kb("notes"))
                    bot.answer_callback_query(call.id)
                    return

                if what == "notes":
                    st["notes"] = None
                    bot.answer_callback_query(call.id)
                    _finish(bot, workout_service, ctx)
                    return

            bot.answer_callback_query(call.id, "Неизвестное действие")

        except Exception as e:
            bot.answer_callback_query(call.id, "Ошибка")
            bot.send_message(ctx.chat_id, "❌ " + str(e), reply_markup=main_menu_kb())


    def _step_custom_activity(m, bot_):
        ctx = _Ctx(chat_id=m.chat.id, user_id=m.from_user.id)
        st = _get(ctx)

        activity = (m.text or "").strip().lower()
        if not activity:
            bot_.send_message(ctx.chat_id, "Пусто. Введи тип активности текстом:")
            bot_.register_next_step_handler(m, _step_custom_activity, bot_)
            return

        st["activity"] = activity
        bot_.send_message(ctx.chat_id, "Выбери дату:", reply_markup=workout_date_kb())

    def _step_custom_date(m, bot_):
        ctx = _Ctx(chat_id=m.chat.id, user_id=m.from_user.id)
        st = _get(ctx)

        raw = (m.text or "").strip()
        try:
            st["date"] = date.fromisoformat(raw)
        except ValueError:
            bot_.send_message(ctx.chat_id, "❌ Неверный формат. Пример: 2026-01-12")
            bot_.register_next_step_handler(m, _step_custom_date, bot_)
            return

        bot_.send_message(ctx.chat_id, "Что будем вводить?", reply_markup=workout_metric_kb())

    def _step_distance(m, bot_):
        ctx = _Ctx(chat_id=m.chat.id, user_id=m.from_user.id)
        st = _get(ctx)

        raw = (m.text or "").strip().replace(",", ".")
        try:
            val = float(raw)
            if val <= 0:
                raise ValueError()
        except ValueError:
            bot_.send_message(ctx.chat_id, "❌ Введи число > 0 (например 5 или 3.5):")
            bot_.register_next_step_handler(m, _step_distance, bot_)
            return

        st["distance_km"] = val
        st["duration_min"] = None

        st["awaiting"] = "calories"
        bot_.send_message(ctx.chat_id, "Калории? (можно пропустить)", reply_markup=skip_kb("calories"))
        bot_.register_next_step_handler(m, _step_calories_or_text, bot_)

    def _step_duration(m, bot_):
        ctx = _Ctx(chat_id=m.chat.id, user_id=m.from_user.id)
        st = _get(ctx)

        raw = (m.text or "").strip()
        try:
            val = int(raw)
            if val <= 0:
                raise ValueError()
        except ValueError:
            bot_.send_message(ctx.chat_id, "❌ Введи целое число > 0 (например 30):")
            bot_.register_next_step_handler(m, _step_duration, bot_)
            return

        st["duration_min"] = float(val)
        st["distance_km"] = None

        st["awaiting"] = "calories"
        bot_.send_message(ctx.chat_id, "Калории? (можно пропустить)", reply_markup=skip_kb("calories"))
        bot_.register_next_step_handler(m, _step_calories_or_text, bot_)

    def _step_calories_or_text(m, bot_):
        ctx = _Ctx(chat_id=m.chat.id, user_id=m.from_user.id)
        st = _get(ctx)

        raw = (m.text or "").strip()

        if not raw:
            bot_.send_message(ctx.chat_id, "Введи калории числом или нажми «Пропустить».")
            bot_.register_next_step_handler(m, _step_calories_or_text, bot_)
            return

        try:
            cal = int(raw)
            if cal < 0:
                raise ValueError()
            st["calories"] = cal
            st["awaiting"] = "notes"
            bot_.send_message(ctx.chat_id, "Заметка? (можно пропустить)", reply_markup=skip_kb("notes"))
            bot_.register_next_step_handler(m, _step_notes, bot_)
            return
        except ValueError:
            # иначе считаем это заметкой, калории = None
            st["calories"] = None
            st["notes"] = raw
            _finish(bot_, workout_service, ctx)


    def _step_notes(m, bot_):
        ctx = _Ctx(chat_id=m.chat.id, user_id=m.from_user.id)
        st = _get(ctx)

        raw = (m.text or "").strip()
        st["notes"] = raw if raw else None
        _finish(bot_, workout_service, ctx)

    def _finish(bot_, workout_service_, ctx: _Ctx):
        st = _get(ctx)

        if "activity" not in st or "date" not in st:
            _reset(ctx)
            bot_.send_message(ctx.chat_id, "❌ Диалог сломался. Нажми «➕ Тренировка» ещё раз.", reply_markup=main_menu_kb())
            return

        dto = AddWorkoutDTO(
            activity=st["activity"],
            date=st["date"],
            duration_min=st.get("duration_min"),
            distance_km=st.get("distance_km"),
            calories=st.get("calories"),
            notes=st.get("notes"),
        )

        workout, achieved = workout_service_.add_workout(ctx.user_id, dto)

        parts = [f"✅ Добавил: {workout.activity} — {workout.date.isoformat()}"]
        if workout.distance_km is not None:
            parts.append(f"Дистанция: {workout.distance_km:.2f} км")
        if workout.duration_min is not None:
            parts.append(f"Время: {int(workout.duration_min)} мин")
        if workout.calories is not None:
            parts.append(f"Калории: {workout.calories}")
        if workout.notes:
            parts.append(f"Заметка: {workout.notes}")

        bot_.send_message(ctx.chat_id, "\n".join(parts), reply_markup=main_menu_kb())

        if achieved:
            bot_.send_message(
                ctx.chat_id,
                "🎉 Цель выполнена!\n" + "\n".join(f"• {t}" for t in achieved),
                reply_markup=main_menu_kb(),
            )

        _reset(ctx)


