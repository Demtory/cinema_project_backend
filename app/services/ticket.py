from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP

from app.core.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.models.ticket import Ticket
from app.repositories.session import SessionRepository
from app.repositories.ticket import TicketRepository
from app.schemas.ticket import (
    DiscountType,
    TicketCreate,
    TicketStatus,
    TicketUpdate,
)

WEEKEND_SURCHARGE_PERCENT = 20

DISCOUNT_PERCENTS: dict[DiscountType, int] = {
    DiscountType.NONE: 0,
    DiscountType.STUDENT: 20,
    DiscountType.CHILD: 50,
    DiscountType.SENIOR: 30,
}


class TicketService:
    def __init__(
        self,
        ticket_repo: TicketRepository,
        session_repo: SessionRepository,
    ):
        self.ticket_repo = ticket_repo
        self.session_repo = session_repo

    @staticmethod
    def compute_price(
        base_price: Decimal,
        start_time: datetime,
        discount_type: DiscountType,
    ) -> Decimal:
        is_weekend = start_time.weekday() >= 5
        discount_percent = DISCOUNT_PERCENTS[discount_type]

        price = base_price
        if is_weekend:
            price = price * Decimal(100 + WEEKEND_SURCHARGE_PERCENT) / Decimal(100)

        price = price * Decimal(100 - discount_percent) / Decimal(100)
        return price.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    async def get_tickets(
        self,
        current_user_id: int,
        is_admin: bool = False,
        session_id: int | None = None,
        status: TicketStatus | None = None,
        user_id: int | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> dict:
        effective_user_id = user_id if is_admin else current_user_id
        items, total = await self.ticket_repo.get_all(
            session_id=session_id,
            status=status,
            user_id=effective_user_id,
            limit=limit,
            offset=offset,
        )
        return {
            "items": items,
            "total": total,
            "limit": limit,
            "offset": offset,
        }

    async def get_ticket(
        self,
        ticket_id: int,
        current_user_id: int,
        is_admin: bool = False,
    ) -> Ticket:
        ticket = await self.ticket_repo.get_by_id(ticket_id)
        if not ticket:
            raise NotFoundError(f"Билет с id {ticket_id} не найден")
        if not is_admin and ticket.user_id != current_user_id:
            raise ForbiddenError("Нет доступа к чужому билету")
        return ticket

    async def book_ticket(self, data: TicketCreate, user_id: int) -> Ticket:
        session = await self.session_repo.get_by_id(data.session_id)
        if not session:
            raise NotFoundError(f"Сеанс с id {data.session_id} не найден")

        if session.start_time <= datetime.now(timezone.utc):
            raise BadRequestError("Нельзя забронировать билет на уже начавшийся сеанс")

        if data.seat_number < 1 or data.seat_number > session.total_seats:
            raise BadRequestError(
                f"Место должно быть в диапазоне от 1 до {session.total_seats}"
            )

        existing = await self.ticket_repo.get_active_by_session_and_seat(
            session_id=data.session_id,
            seat_number=data.seat_number,
        )
        if existing:
            raise ConflictError(
                f"Место {data.seat_number} на сеанс {data.session_id} уже занято"
            )

        final_price = self.compute_price(
            base_price=session.base_price,
            start_time=session.start_time,
            discount_type=data.discount_type,
        )

        return await self.ticket_repo.create(
            session_id=data.session_id,
            user_id=user_id,
            seat_number=data.seat_number,
            discount_type=data.discount_type,
            final_price=final_price,
            status=TicketStatus.BOOKED,
        )

    async def update_ticket(
        self,
        ticket_id: int,
        data: TicketUpdate,
        current_user_id: int,
        is_admin: bool = False,
    ) -> Ticket:
        ticket = await self.ticket_repo.get_by_id(ticket_id)
        if not ticket:
            raise NotFoundError(f"Билет с id {ticket_id} не найден")
        if not is_admin and ticket.user_id != current_user_id:
            raise ForbiddenError("Нет доступа к чужому билету")

        session = await self.session_repo.get_by_id(ticket.session_id)
        if not session:
            raise NotFoundError(f"Сеанс с id {ticket.session_id} не найден")

        if session.start_time <= datetime.now(timezone.utc):
            raise BadRequestError("Нельзя изменить или отменить билет после начала сеанса")

        if ticket.status == TicketStatus.CANCELLED and data.status == TicketStatus.CANCELLED:
            raise BadRequestError("Билет уже отменён")

        if data.seat_number < 1 or data.seat_number > session.total_seats:
            raise BadRequestError(
                f"Место должно быть в диапазоне от 1 до {session.total_seats}"
            )

        if data.status == TicketStatus.BOOKED:
            existing = await self.ticket_repo.get_active_by_session_and_seat(
                session_id=ticket.session_id,
                seat_number=data.seat_number,
            )
            if existing and existing.id != ticket.id:
                raise ConflictError(
                    f"Место {data.seat_number} на сеанс {ticket.session_id} уже занято"
                )

        final_price = self.compute_price(
            base_price=session.base_price,
            start_time=session.start_time,
            discount_type=data.discount_type,
        )

        updated = await self.ticket_repo.update(
            ticket_id=ticket_id,
            seat_number=data.seat_number,
            discount_type=data.discount_type,
            final_price=final_price,
            status=data.status,
        )
        if not updated:
            raise NotFoundError(f"Билет с id {ticket_id} не найден")
        return updated

    async def delete_ticket(
        self,
        ticket_id: int,
        current_user_id: int,
        is_admin: bool = False,
    ) -> None:
        ticket = await self.ticket_repo.get_by_id(ticket_id)
        if not ticket:
            raise NotFoundError(f"Билет с id {ticket_id} не найден")
        if not is_admin and ticket.user_id != current_user_id:
            raise ForbiddenError("Нет доступа к чужому билету")

        await self.ticket_repo.delete(ticket_id)
