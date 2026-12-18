from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import ForbiddenException, InvalidTokenException
from app.core.security import decode_access_token
from app.models.user import User
from app.repositories.movie import MovieRepository
from app.repositories.refresh_token import RefreshTokenRepository
from app.repositories.session import SessionRepository
from app.repositories.ticket import TicketRepository
from app.repositories.user import UserRepository
from app.schemas.user import UserRole
from app.services.auth import AuthService
from app.services.movie import MovieService
from app.services.session import SessionService
from app.services.ticket import TicketService
from app.services.user import UserService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_user_repo(db: AsyncSession = Depends(get_db)) -> UserRepository:
    return UserRepository(db)


def get_refresh_token_repo(
    db: AsyncSession = Depends(get_db),
) -> RefreshTokenRepository:
    return RefreshTokenRepository(db)


def get_movie_repo(db: AsyncSession = Depends(get_db)) -> MovieRepository:
    return MovieRepository(db)


def get_session_repo(db: AsyncSession = Depends(get_db)) -> SessionRepository:
    return SessionRepository(db)


def get_ticket_repo(db: AsyncSession = Depends(get_db)) -> TicketRepository:
    return TicketRepository(db)


def get_auth_service(
    user_repo: UserRepository = Depends(get_user_repo),
    refresh_token_repo: RefreshTokenRepository = Depends(get_refresh_token_repo),
) -> AuthService:
    return AuthService(
        user_repo=user_repo,
        refresh_token_repo=refresh_token_repo,
    )


def get_user_service(
    user_repo: UserRepository = Depends(get_user_repo),
) -> UserService:
    return UserService(user_repo=user_repo)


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
) -> TicketService:
    return TicketService(
        ticket_repo=ticket_repo,
        session_repo=session_repo,
    )


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    user_repo: UserRepository = Depends(get_user_repo),
) -> User:
    payload = decode_access_token(token)
    user_id = payload.get("user_id")
    if user_id is None:
        raise InvalidTokenException("Невалидный токен")

    user = await user_repo.get_by_id(user_id)
    if not user:
        raise InvalidTokenException("Пользователь не найден")
    return user


async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.ADMIN.value:
        raise ForbiddenException("Доступ разрешён только администраторам")
    return current_user
