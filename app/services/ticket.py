from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP

from app.repositories.session import SessionRepository
from app.repositories.ticket import TicketRecord, TicketRepository
from app.schemas.ticket import (
    DiscountType,
    PriceCalculationResponse,
    TicketCreate,
    TicketStatus,
    TicketUpdate,
)
from app.services.exceptions import BadRequestError, ConflictError, NotFoundError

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
    ) -> tuple[bool, int, int, Decimal]:
        is_weekend = start_time.weekday() >= 5
        weekend_percent = WEEKEND_SURCHARGE_PERCENT if is_weekend else 0
        discount_percent = DISCOUNT_PERCENTS[discount_type]

        price = base_price
        if is_weekend:
            price = price * Decimal(100 + weekend_percent) / Decimal(100)

        price = price * Decimal(100 - discount_percent) / Decimal(100)
        final_price = price.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        return is_weekend, weekend_percent, discount_percent, final_price

    async def get_tickets(self) -> list[TicketRecord]:
        return await self.ticket_repo.get_all()

    async def get_ticket(self, ticket_id: int) -> TicketRecord:
        ticket = await self.ticket_repo.get_by_id(ticket_id)
        if not ticket:
            raise NotFoundError(f"Билет с id {ticket_id} не найден")
        return ticket

    async def calculate_price(
        self, session_id: int, discount_type: DiscountType
    ) -> PriceCalculationResponse:
        session = await self.session_repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Сеанс с id {session_id} не найден")

        is_weekend, weekend_percent, discount_percent, final_price = self.compute_price(
            base_price=session.base_price,
            start_time=session.start_time,
            discount_type=discount_type,
        )

        return PriceCalculationResponse(
            session_id=session.id,
            base_price=session.base_price,
            is_weekend=is_weekend,
            weekend_surcharge_percent=weekend_percent,
            discount_type=discount_type,
            discount_percent=discount_percent,
            final_price=final_price,
        )

    async def book_ticket(self, data: TicketCreate) -> TicketRecord:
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

        _, _, _, final_price = self.compute_price(
            base_price=session.base_price,
            start_time=session.start_time,
            discount_type=data.discount_type,
        )

        return await self.ticket_repo.create(
            session_id=data.session_id,
            user_id=data.user_id,
            seat_number=data.seat_number,
            discount_type=data.discount_type,
            final_price=final_price,
            status=TicketStatus.BOOKED,
        )

    async def update_ticket(self, ticket_id: int, data: TicketUpdate) -> TicketRecord:
        ticket = await self.ticket_repo.get_by_id(ticket_id)
        if not ticket:
            raise NotFoundError(f"Билет с id {ticket_id} не найден")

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

        _, _, _, final_price = self.compute_price(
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

    async def delete_ticket(self, ticket_id: int) -> None:
        deleted = await self.ticket_repo.delete(ticket_id)
        if not deleted:
            raise NotFoundError(f"Билет с id {ticket_id} не найден")
