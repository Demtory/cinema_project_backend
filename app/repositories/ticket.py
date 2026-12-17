from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ticket import Ticket
from app.schemas.ticket import DiscountType, TicketStatus
from app.core.exceptions import ConflictError


class TicketRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(self) -> list[Ticket]:
        result = await self.db.scalars(select(Ticket).order_by(Ticket.id))
        return list(result.all())

    async def get_by_id(self, ticket_id: int) -> Ticket | None:
        return await self.db.get(Ticket, ticket_id)

    async def get_active_by_session(self, session_id: int) -> list[Ticket]:
        stmt = select(Ticket).where(
            Ticket.session_id == session_id,
            Ticket.status == TicketStatus.BOOKED.value,
        )
        result = await self.db.scalars(stmt)
        return list(result.all())

    async def get_active_by_session_and_seat(
        self, session_id: int, seat_number: int
    ) -> Ticket | None:
        stmt = select(Ticket).where(
            Ticket.session_id == session_id,
            Ticket.seat_number == seat_number,
            Ticket.status == TicketStatus.BOOKED.value,
        )
        return await self.db.scalar(stmt)

    async def create(
        self,
        session_id: int,
        user_id: int,
        seat_number: int,
        discount_type: DiscountType,
        final_price: Decimal,
        status: TicketStatus = TicketStatus.BOOKED,
    ) -> Ticket:
        ticket = Ticket(
            session_id=session_id,
            user_id=user_id,
            seat_number=seat_number,
            discount_type=discount_type.value,
            final_price=final_price,
            status=status.value,
        )
        self.db.add(ticket)
        try:
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            if "uq_tickets_session_seat_booked" in str(exc.orig):
                raise ConflictError(
                    f"Место {seat_number} на сеанс {session_id} уже занято"
                )
            raise
        await self.db.refresh(ticket)
        return ticket

    async def update(
        self,
        ticket_id: int,
        seat_number: int,
        discount_type: DiscountType,
        final_price: Decimal,
        status: TicketStatus,
    ) -> Ticket | None:
        ticket = await self.db.get(Ticket, ticket_id)
        if not ticket:
            return None

        ticket.seat_number = seat_number
        ticket.discount_type = discount_type.value
        ticket.final_price = final_price
        ticket.status = status.value

        try:
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            if "uq_tickets_session_seat_booked" in str(exc.orig):
                raise ConflictError(
                    f"Место {seat_number} на сеанс {ticket.session_id} уже занято"
                )
            raise
        await self.db.refresh(ticket)
        return ticket

    async def delete(self, ticket_id: int) -> bool:
        ticket = await self.db.get(Ticket, ticket_id)
        if not ticket:
            return False

        await self.db.delete(ticket)
        await self.db.commit()
        return True
