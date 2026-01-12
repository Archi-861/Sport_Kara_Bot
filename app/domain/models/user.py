from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    id: int
    tg_id: int
    username: str | None