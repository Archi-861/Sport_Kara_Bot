from dataclasses import dataclass
from typing import Callable
import csv
import io
import json
from app.application.ports.uow import UnitOfWork



UowFactory = Callable[[], UnitOfWork]


@dataclass
class ExportService:
    uow_factory: UowFactory



    def export_csv_bytes(self, tg_id: int) -> tuple[str, bytes]:
        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            items = uow.workouts.list_all(user.id)

        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(["date", "activity", "distance_km", "duration_min", "calories", "notes"])

        for w in items:
            writer.writerow([
                w.date.isoformat(),
                w.activity,
                "" if w.distance_km is None else f"{w.distance_km:.2f}",
                "" if w.duration_min is None else f"{int(w.duration_min)}",
                "" if w.calories is None else str(w.calories),
                "" if not w.notes else w.notes,
            ])

        filename = "workouts.csv"
        return filename, out.getvalue().encode("utf-8-sig")



    def export_json_bytes(self, tg_id: int) -> tuple[str, bytes]:
        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if not user:
                raise ValueError("Пользователь не зарегистрирован. Нажми /start")

            items = uow.workouts.list_all(user.id)

        payload = []
        for w in items:
            payload.append({
                "date": w.date.isoformat(),
                "activity": w.activity,
                "distance_km": w.distance_km,
                "duration_min": w.duration_min,
                "calories": w.calories,
                "notes": w.notes,
            })

        text = json.dumps(payload, ensure_ascii=False, indent=2)
        filename = "workouts.json"
        return filename, text.encode("utf-8")
