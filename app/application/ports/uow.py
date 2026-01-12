from typing import Protocol
from app.application.ports.repositories import UsersRepo, WorkoutsRepo, GoalsRepo, RemindersRepo


class UnitOfWork(Protocol):
    users: UsersRepo
    workouts: WorkoutsRepo
    goals: GoalsRepo
    reminders: RemindersRepo

    def commit(self) -> None: ...
    def rollback(self) -> None: ...