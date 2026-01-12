from dataclasses import dataclass
from typing import Callable
from app.application.ports.uow import UnitOfWork
from app.domain.models.user import User


UowFactory = Callable[[], UnitOfWork]


@dataclass
class UserService:
    uow_factory: UowFactory


    def ensure_registered(self, tg_id: int, username: str | None) -> tuple[User, bool]:
        with self.uow_factory() as uow:
            user = uow.users.get_by_tg_id(tg_id)
            if user:
                return user, False

            user = uow.users.add(tg_id, username)
            return user, True


    def register(self, tg_id: int, username: str | None) -> tuple[User, bool]:
        return self.ensure_registered(tg_id, username)
