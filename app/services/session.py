from datetime import datetime, timedelta, timezone

from app.core.exceptions import (
    InvalidDateRangeException,
    InvalidSeatsCountException,
    MovieNotFoundException,
    SessionNotFoundException,
    SessionTimeConflictException,
)
from app.models.session import Session
from app.repositories.movie import MovieRepository
from app.repositories.session import SessionRepository
from app.repositories.ticket import TicketRepository
from app.schemas.session import SessionCreate, SessionSeatsResponse, SessionUpdate

CLEANING_BUFFER_MINUTES = 15


class SessionService:
    def __init__(
        self,
        session_repo: SessionRepository,
        movie_repo: MovieRepository,
        ticket_repo: TicketRepository,
    ):
        self.session_repo = session_repo
        self.movie_repo = movie_repo
        self.ticket_repo = ticket_repo

    @staticmethod
    def _to_utc(value: datetime | None) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)

    async def get_sessions(
        self,
        movie_id: int | None = None,
        hall_name: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> dict:
        clean_hall = hall_name.strip() if hall_name and hall_name.strip() else None
        utc_from = self._to_utc(date_from)
        utc_to = self._to_utc(date_to)

        if utc_from is not None and utc_to is not None and utc_from > utc_to:
            raise InvalidDateRangeException()

        items, total = await self.session_repo.get_all(
            movie_id=movie_id,
            hall_name=clean_hall,
            date_from=utc_from,
            date_to=utc_to,
            limit=limit,
            offset=offset,
        )
        return {
            "items": items,
            "total": total,
            "limit": limit,
            "offset": offset,
        }

    async def get_session(self, session_id: int) -> Session:
        session = await self.session_repo.get_by_id(session_id)
        if not session:
            raise SessionNotFoundException(session_id)
        return session

    async def create_session(self, data: SessionCreate) -> Session:
        movie = await self.movie_repo.get_by_id(data.movie_id)
        if not movie:
            raise MovieNotFoundException(data.movie_id)

        await self._check_hall_overlap(
            hall_name=data.hall_name,
            start_time=data.start_time,
            duration_minutes=movie.duration_minutes,
        )
        return await self.session_repo.create(data)

    async def update_session(self, session_id: int, data: SessionUpdate) -> Session:
        existing = await self.session_repo.get_by_id(session_id)
        if not existing:
            raise SessionNotFoundException(session_id)

        movie = await self.movie_repo.get_by_id(data.movie_id)
        if not movie:
            raise MovieNotFoundException(data.movie_id)

        active_tickets = await self.ticket_repo.get_active_by_session(session_id)
        if active_tickets:
            max_booked_seat = max(ticket.seat_number for ticket in active_tickets)
            if data.total_seats < max_booked_seat:
                raise InvalidSeatsCountException(
                    requested_seats=data.total_seats,
                    max_booked_seat=max_booked_seat,
                )

        await self._check_hall_overlap(
            hall_name=data.hall_name,
            start_time=data.start_time,
            duration_minutes=movie.duration_minutes,
            exclude_session_id=session_id,
        )

        updated = await self.session_repo.update(session_id, data)
        if not updated:
            raise SessionNotFoundException(session_id)
        return updated

    async def delete_session(self, session_id: int) -> None:
        deleted = await self.session_repo.delete(session_id)
        if not deleted:
            raise SessionNotFoundException(session_id)

    async def get_session_seats(self, session_id: int) -> SessionSeatsResponse:
        session = await self.get_session(session_id)
        active_tickets = await self.ticket_repo.get_active_by_session(session_id)

        booked_seats = sorted(ticket.seat_number for ticket in active_tickets)
        booked_set = set(booked_seats)
        available_seats = [
            seat for seat in range(1, session.total_seats + 1) if seat not in booked_set
        ]

        return SessionSeatsResponse(
            session_id=session.id,
            total_seats=session.total_seats,
            booked_seats=booked_seats,
            available_seats=available_seats,
            available_count=len(available_seats),
        )

    async def _check_hall_overlap(
        self,
        hall_name: str,
        start_time: datetime,
        duration_minutes: int,
        exclude_session_id: int | None = None,
    ) -> None:
        new_end = start_time + timedelta(minutes=duration_minutes + CLEANING_BUFFER_MINUTES)
        hall_sessions = await self.session_repo.get_by_hall(hall_name)

        for other in hall_sessions:
            if exclude_session_id is not None and other.id == exclude_session_id:
                continue

            other_duration = other.movie.duration_minutes if other.movie else 0
            other_end = other.start_time + timedelta(
                minutes=other_duration + CLEANING_BUFFER_MINUTES
            )

            if start_time < other_end and other.start_time < new_end:
                raise SessionTimeConflictException(
                    hall_name=hall_name,
                    conflict_session_id=other.id,
                )
