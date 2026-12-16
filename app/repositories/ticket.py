from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal

from app.schemas.ticket import DiscountType, TicketStatus


@dataclass
class TicketRecord:
    id: int
    session_id: int
    user_id: int
    seat_number: int
    discount_type: DiscountType
    final_price: Decimal
    status: TicketStatus
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class TicketRepository:
    def __init__(self):
        self._items: dict[int, TicketRecord] = {}
        self._next_id = 1

    async def get_all(self) -> list[TicketRecord]:
        return list(self._items.values())

    async def get_by_id(self, ticket_id: int) -> TicketRecord | None:
        return self._items.get(ticket_id)

    async def get_active_by_session(self, session_id: int) -> list[TicketRecord]:
        return [
            item
            for item in self._items.values()
            if item.session_id == session_id and item.status == TicketStatus.BOOKED
        ]

    async def get_active_by_session_and_seat(
        self, session_id: int, seat_number: int
    ) -> TicketRecord | None:
        for item in self._items.values():
            if (
                item.session_id == session_id
                and item.seat_number == seat_number
                and item.status == TicketStatus.BOOKED
            ):
                return item
        return None

    async def create(
        self,
        session_id: int,
        user_id: int,
        seat_number: int,
        discount_type: DiscountType,
        final_price: Decimal,
        status: TicketStatus = TicketStatus.BOOKED,
    ) -> TicketRecord:
        ticket = TicketRecord(
            id=self._next_id,
            session_id=session_id,
            user_id=user_id,
            seat_number=seat_number,
            discount_type=discount_type,
            final_price=final_price,
            status=status,
        )
        self._items[ticket.id] = ticket
        self._next_id += 1
        return ticket

    async def update(
        self,
        ticket_id: int,
        seat_number: int,
        discount_type: DiscountType,
        final_price: Decimal,
        status: TicketStatus,
    ) -> TicketRecord | None:
        ticket = self._items.get(ticket_id)
        if not ticket:
            return None

        ticket.seat_number = seat_number
        ticket.discount_type = discount_type
        ticket.final_price = final_price
        ticket.status = status
        return ticket

    async def delete(self, ticket_id: int) -> bool:
        return self._items.pop(ticket_id, None) is not None

    async def delete_by_session_id(self, session_id: int) -> None:
        to_delete = [tid for tid, item in self._items.items() if item.session_id == session_id]
        for tid in to_delete:
            del self._items[tid]

    def clear(self) -> None:
        self._items.clear()
        self._next_id = 1
