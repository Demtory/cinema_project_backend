from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal

from app.schemas.session import SessionCreate, SessionUpdate


@dataclass
class SessionRecord:
    id: int
    movie_id: int
    hall_name: str
    start_time: datetime
    base_price: Decimal
    total_seats: int
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class SessionRepository:
    def __init__(self):
        self._items: dict[int, SessionRecord] = {}
        self._next_id = 1

    async def get_all(self) -> list[SessionRecord]:
        return list(self._items.values())

    async def get_by_id(self, session_id: int) -> SessionRecord | None:
        return self._items.get(session_id)

    async def get_by_hall(self, hall_name: str) -> list[SessionRecord]:
        normalized = hall_name.lower()
        return [
            item
            for item in self._items.values()
            if item.hall_name.lower() == normalized
        ]

    async def create(self, data: SessionCreate) -> SessionRecord:
        session = SessionRecord(
            id=self._next_id,
            movie_id=data.movie_id,
            hall_name=data.hall_name,
            start_time=data.start_time,
            base_price=data.base_price,
            total_seats=data.total_seats,
        )
        self._items[session.id] = session
        self._next_id += 1
        return session

    async def update(self, session_id: int, data: SessionUpdate) -> SessionRecord | None:
        session = self._items.get(session_id)
        if not session:
            return None

        session.movie_id = data.movie_id
        session.hall_name = data.hall_name
        session.start_time = data.start_time
        session.base_price = data.base_price
        session.total_seats = data.total_seats
        return session

    async def delete(self, session_id: int) -> bool:
        return self._items.pop(session_id, None) is not None

    async def delete_by_movie_id(self, movie_id: int) -> list[int]:
        to_delete = [sid for sid, item in self._items.items() if item.movie_id == movie_id]
        for sid in to_delete:
            del self._items[sid]
        return to_delete

    def clear(self) -> None:
        self._items.clear()
        self._next_id = 1
