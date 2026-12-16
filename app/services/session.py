from datetime import datetime, timedelta

from app.repositories.movie import MovieRepository
from app.repositories.session import SessionRecord, SessionRepository
from app.repositories.ticket import TicketRepository
from app.schemas.session import SessionCreate, SessionSeatsResponse, SessionUpdate
from app.services.exceptions import BadRequestError, ConflictError, NotFoundError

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

    async def get_sessions(self) -> list[SessionRecord]:
        return await self.session_repo.get_all()

    async def get_session(self, session_id: int) -> SessionRecord:
        session = await self.session_repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Сеанс с id {session_id} не найден")
        return session

    async def create_session(self, data: SessionCreate) -> SessionRecord:
        movie = await self.movie_repo.get_by_id(data.movie_id)
        if not movie:
            raise NotFoundError(f"Фильм с id {data.movie_id} не найден")

        await self._check_hall_overlap(
            hall_name=data.hall_name,
            start_time=data.start_time,
            duration_minutes=movie.duration_minutes,
        )
        return await self.session_repo.create(data)

    async def update_session(self, session_id: int, data: SessionUpdate) -> SessionRecord:
        existing = await self.session_repo.get_by_id(session_id)
        if not existing:
            raise NotFoundError(f"Сеанс с id {session_id} не найден")

        movie = await self.movie_repo.get_by_id(data.movie_id)
        if not movie:
            raise NotFoundError(f"Фильм с id {data.movie_id} не найден")

        active_tickets = await self.ticket_repo.get_active_by_session(session_id)
        if active_tickets:
            max_booked_seat = max(ticket.seat_number for ticket in active_tickets)
            if data.total_seats < max_booked_seat:
                raise BadRequestError(
                    f"Нельзя уменьшить число мест до {data.total_seats}: уже занято место {max_booked_seat}"
                )

        await self._check_hall_overlap(
            hall_name=data.hall_name,
            start_time=data.start_time,
            duration_minutes=movie.duration_minutes,
            exclude_session_id=session_id,
        )

        updated = await self.session_repo.update(session_id, data)
        if not updated:
            raise NotFoundError(f"Сеанс с id {session_id} не найден")
        return updated

    async def delete_session(self, session_id: int) -> None:
        session = await self.session_repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Сеанс с id {session_id} не найден")

        await self.ticket_repo.delete_by_session_id(session_id)
        await self.session_repo.delete(session_id)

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

            other_movie = await self.movie_repo.get_by_id(other.movie_id)
            other_duration = other_movie.duration_minutes if other_movie else 0
            other_end = other.start_time + timedelta(
                minutes=other_duration + CLEANING_BUFFER_MINUTES
            )

            if start_time < other_end and other.start_time < new_end:
                raise ConflictError(
                    f"Зал '{hall_name}' занят в это время (пересечение с сеансом id={other.id})"
                )
