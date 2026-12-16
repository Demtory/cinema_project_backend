from fastapi import Depends

from app.repositories.movie import MovieRepository
from app.repositories.session import SessionRepository
from app.repositories.ticket import TicketRepository
from app.services.movie import MovieService
from app.services.session import SessionService
from app.services.ticket import TicketService

_movie_repo = MovieRepository()
_session_repo = SessionRepository()
_ticket_repo = TicketRepository()


def get_movie_repo() -> MovieRepository:
    return _movie_repo


def get_session_repo() -> SessionRepository:
    return _session_repo


def get_ticket_repo() -> TicketRepository:
    return _ticket_repo


def get_movie_service(
    movie_repo: MovieRepository = Depends(get_movie_repo),
    session_repo: SessionRepository = Depends(get_session_repo),
    ticket_repo: TicketRepository = Depends(get_ticket_repo),
) -> MovieService:
    return MovieService(
        movie_repo=movie_repo,
        session_repo=session_repo,
        ticket_repo=ticket_repo,
    )


def get_session_service(
    session_repo: SessionRepository = Depends(get_session_repo),
    movie_repo: MovieRepository = Depends(get_movie_repo),
    ticket_repo: TicketRepository = Depends(get_ticket_repo),
) -> SessionService:
    return SessionService(
        session_repo=session_repo,
        movie_repo=movie_repo,
        ticket_repo=ticket_repo,
    )


def get_ticket_service(
    ticket_repo: TicketRepository = Depends(get_ticket_repo),
    session_repo: SessionRepository = Depends(get_session_repo),
) -> TicketService:
    return TicketService(
        ticket_repo=ticket_repo,
        session_repo=session_repo,
    )
