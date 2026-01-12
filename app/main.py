import time
import threading
import logging
from app.presentation.telegram.bot import create_bot
from app.infrastructure.sqlite.db import init_db
from app.infrastructure.sqlite.uow import SqliteUnitOfWork
from app.application.services.users import UserService
from app.application.services.workouts import WorkoutService
from app.application.services.workout_history import WorkoutHistoryService
from app.application.services.statistics import StatisticsService
from app.application.services.goals import GoalService
from app.application.services.reminders import ReminderService
from app.application.services.export_data import ExportService
import os
from dotenv import load_dotenv
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is not set. Create .env or set environment variable.")

logging.basicConfig(level=logging.INFO)


def reminder_loop(bot, reminder_service: ReminderService, uow_factory, interval_sec: int = 10) -> None:
    while True:
        try:
            user_ids = reminder_service.users_to_notify()

            for user_id in user_ids:
                with uow_factory() as uow:
                    row = uow._conn.execute(
                        "SELECT tg_id FROM users WHERE id = ?",
                        (user_id,),
                    ).fetchone()
                    if not row:
                        continue
                    tg_id = row["tg_id"]

                bot.send_message(
                    tg_id,
                    "⏰ Давно не было тренировок. Может, сделаем короткую сегодня? 💪",
                )

        except Exception as e:
            logging.exception("Reminder loop error: %s", e)

        time.sleep(interval_sec)


def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN пустой. Заполни в app/config.py")

    init_db()

    services = {
        "user_service": UserService(uow_factory=SqliteUnitOfWork),
        "workout_service": WorkoutService(uow_factory=SqliteUnitOfWork),
        "workout_history_service": WorkoutHistoryService(uow_factory=SqliteUnitOfWork),
        "statistics_service": StatisticsService(uow_factory=SqliteUnitOfWork),
        "goal_service": GoalService(uow_factory=SqliteUnitOfWork),
        "reminder_service": ReminderService(uow_factory=SqliteUnitOfWork),
        "export_service": ExportService(uow_factory=SqliteUnitOfWork),
    }

    bot = create_bot(BOT_TOKEN, services)

    t = threading.Thread(
        target=reminder_loop,
        args=(bot, services["reminder_service"], SqliteUnitOfWork, 600),
        daemon=True,
    )
    t.start()

    while True:
        try:
            bot.infinity_polling(timeout=60, long_polling_timeout=60, skip_pending=True)
        except Exception as e:
            logging.exception("Polling crashed: %s", e)
            time.sleep(5)


if __name__ == "__main__":
    main()