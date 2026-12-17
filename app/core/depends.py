from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.repositories.movie import MovieRepository
from app.repositories.session import SessionRepository
from app.repositories.ticket import TicketRepository
from app.repositories.user import UserRepository
from app.services.movie import MovieService
from app.services.session import SessionService
from app.services.ticket import TicketService


def get_user_repo(db: AsyncSession = Depends(get_db)) -> UserRepository:
    return UserRepository(db)


def get_movie_repo(db: AsyncSession = Depends(get_db)) -> MovieRepository:
    return MovieRepository(db)


def get_session_repo(db: AsyncSession = Depends(get_db)) -> SessionRepository:
    return SessionRepository(db)


def get_ticket_repo(db: AsyncSession = Depends(get_db)) -> TicketRepository:
    return TicketRepository(db)


def get_movie_service(
    movie_repo: MovieRepository = Depends(get_movie_repo),
) -> MovieService:
    return MovieService(movie_repo=movie_repo)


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
    user_repo: UserRepository = Depends(get_user_repo),
) -> TicketService:
    return TicketService(
        ticket_repo=ticket_repo,
        session_repo=session_repo,
        user_repo=user_repo,
    )
