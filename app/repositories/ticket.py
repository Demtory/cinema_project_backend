from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import SeatAlreadyBookedException
from app.models.ticket import Ticket
from app.schemas.ticket import DiscountType, TicketStatus


class TicketRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(
        self,
        session_id: int | None = None,
        status: TicketStatus | None = None,
        user_id: int | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Ticket], int]:
        conditions = []

        if session_id is not None:
            conditions.append(Ticket.session_id == session_id)
        if status is not None:
            conditions.append(Ticket.status == status.value)
        if user_id is not None:
            conditions.append(Ticket.user_id == user_id)

        total = await self.db.scalar(
            select(func.count(Ticket.id)).where(*conditions)
        )
        stmt = (
            select(Ticket)
            .where(*conditions)
            .order_by(Ticket.id)
            .offset(offset)
            .limit(limit)
        )
        result = await self.db.scalars(stmt)
        return list(result.all()), total or 0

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
                raise SeatAlreadyBookedException(
                    session_id=session_id,
                    seat_number=seat_number,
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
                raise SeatAlreadyBookedException(
                    session_id=ticket.session_id,
                    seat_number=seat_number,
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
