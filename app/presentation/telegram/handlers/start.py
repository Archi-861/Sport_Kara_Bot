from telebot import TeleBot
from app.presentation.telegram.ui.keyboards import main_menu_kb


def register(bot: TeleBot, services):
    user_service = services["user_service"]

    @bot.message_handler(commands=["start"])
    def cmd_start(m):

        user, created = user_service.ensure_registered(
            tg_id=m.from_user.id,
            username=m.from_user.username
        )

        if created:
            bot.send_message(
                m.chat.id,
                "Зарегистрировал тебя.\n"
                "Основные команды: /help\n"
                "Добавить тренировку: /add_workout ..."
            )
        else:
            bot.send_message(
                m.chat.id,
                "Ты уже в системе.\n"
                "Команды: /help"
            )

        bot.send_message(
            m.chat.id,
            "Выбирай действие кнопками ниже 👇",
            reply_markup=main_menu_kb(),
        )

    @bot.message_handler(commands=["register"])
    def cmd_register(m):
        user, created = user_service.register(
            tg_id=m.from_user.id,
            username=m.from_user.username
        )

        if created:
            bot.send_message(m.chat.id, "Регистрация завершена.")
        else:
            bot.send_message(m.chat.id, "Ты уже зарегистрирован.")

    @bot.message_handler(commands=["help"])
    def cmd_help(m):
        bot.send_message(
            m.chat.id,
            "Команды:\n"
            "/start — старт\n"
            "/register — регистрация\n"
            "/add_workout — добавить тренировку (скоро)\n"
            "/view_workouts — история (скоро)\n"
            "/set_goal — цель (скоро)\n"
            "/statistics — статистика (скоро)"
        )

