from telebot import TeleBot
from app.presentation.telegram.handlers import start as start_handlers
from app.presentation.telegram.handlers import workouts as workout_handlers
from app.presentation.telegram.handlers import view_workouts as view_workouts_handlers
from app.presentation.telegram.handlers import statistics as statistics_handlers
from app.presentation.telegram.handlers import goals as goals_handlers
from app.presentation.telegram.handlers import reminder as reminder_handlers
from app.presentation.telegram.handlers import workout_flow as workout_flow_handlers
from app.presentation.telegram.handlers import menu as menu_handlers
from app.presentation.telegram.handlers import callbacks as callbacks_handlers
from app.presentation.telegram.handlers import export_data as export_data_handlers
from app.presentation.telegram.handlers import goals_flow as goals_flow_handlers


def create_bot(token: str, services) -> TeleBot:
    bot = TeleBot(token)

    start_handlers.register(bot, services)
    workout_handlers.register(bot, services)
    view_workouts_handlers.register(bot, services)
    statistics_handlers.register(bot, services)
    goals_handlers.register(bot, services)
    reminder_handlers.register(bot, services)
    menu_handlers.register(bot, services)
    callbacks_handlers.register(bot, services)
    workout_flow_handlers.register(bot, services)
    export_data_handlers.register(bot, services)
    goals_flow_handlers.register(bot, services)

    return bot
