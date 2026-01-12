from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Callable
from app.application.ports.uow import UnitOfWork


UowFactory = Callable[[], UnitOfWork]



@dataclass
class ReminderService:
    uow_factory: UowFactory

    def enable(self, tg_id: int, days: int = 2) -> None:
        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            uow.reminders.ensure_row(user.id)
            uow.reminders.set_inactivity_days(user.id, int(days))
            uow.reminders.set_enabled(user.id, True)
            uow.commit()


    def disable(self, tg_id: int) -> None:
        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            uow.reminders.ensure_row(user.id)
            uow.reminders.set_enabled(user.id, False)
            uow.commit()


    def set_hour(self, tg_id: int, hour: int) -> None:
        if not (0 <= hour <= 23):
            raise ValueError("Час должен быть 0..23")

        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            uow.reminders.ensure_row(user.id)
            uow.reminders.set_notify_hour(user.id, int(hour))
            uow.commit()


    def status(self, tg_id: int) -> dict:
        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            uow.reminders.ensure_row(user.id)
            uow.commit()
            return uow.reminders.get(user.id)


    def users_to_notify(self) -> list[int]:
        today = date.today()
        now = datetime.now()
        now_iso = now.isoformat(timespec="seconds")

        notify_user_ids: list[int] = []

        with self.uow_factory() as uow:
            enabled_rows = uow.reminders.list_enabled()

            for r in enabled_rows:
                user_id = int(r["user_id"])
                days = int(r.get("inactivity_days", 2))
                notify_hour = int(r.get("notify_hour", 19))

                if now.hour < notify_hour:
                    continue

                last_notified = r.get("last_notified_at")
                if last_notified:
                    try:
                        if datetime.fromisoformat(last_notified).date() == today:
                            continue
                    except ValueError:
                        pass

                last_row = uow._conn.execute(
                    "SELECT MAX(date) as last_date FROM workouts WHERE user_id=?",
                    (user_id,),
                ).fetchone()

                last_date = last_row["last_date"]
                if last_date:
                    last_dt = date.fromisoformat(last_date)
                else:
                    last_dt = today - timedelta(days=999)

                inactive_for = (today - last_dt).days
                if inactive_for >= days:
                    notify_user_ids.append(user_id)
                    uow.reminders.set_last_notified(user_id, now_iso)

            uow.commit()

        return notify_user_ids