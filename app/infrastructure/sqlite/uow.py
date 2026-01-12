from __future__ import annotations
from typing import Optional
from typing import Protocol
import sqlite3
from app.infrastructure.sqlite.db import create_connection
from app.infrastructure.sqlite.repositories.users import SqliteUsersRepo
from app.infrastructure.sqlite.repositories.workouts import SqliteWorkoutsRepo
from app.application.ports.repositories import UsersRepo, WorkoutsRepo, GoalsRepo
from app.infrastructure.sqlite.repositories.goals import SqliteGoalsRepo
from app.infrastructure.sqlite.repositories.reminders import SqliteRemindersRepo


class SqliteUnitOfWork:
    def __init__(self):
        self._conn: Optional[sqlite3.Connection] = None
        self.users: SqliteUsersRepo | None = None


    def __enter__(self) -> "SqliteUnitOfWork":
        self._conn = create_connection()
        self.users = SqliteUsersRepo(self._conn)
        self.workouts = SqliteWorkoutsRepo(self._conn)
        self.goals = SqliteGoalsRepo(self._conn)
        self.reminders = SqliteRemindersRepo(self._conn)
        return self


    def __exit__(self, exc_type, exc, tb) -> None:
        assert self._conn is not None
        try:
            if exc_type is None:
                self._conn.commit()
            else:
                self._conn.rollback()
        finally:
            self._conn.close()


    def commit(self) -> None:
        assert self._conn is not None
        self._conn.commit()


    def rollback(self) -> None:
        assert self._conn is not None
        self._conn.rollback()



class UnitOfWork(Protocol):
    users: UsersRepo
    workouts: WorkoutsRepo
    goals: GoalsRepo
    reminders: SqliteRemindersRepo
    def commit(self) -> None: ...
    def rollback(self) -> None: ...

