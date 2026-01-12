from typing import Protocol


class Notifier(Protocol):
    def send(self, tg_id: int, text: str) -> None: ...
