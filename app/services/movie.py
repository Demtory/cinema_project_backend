from app.repositories.movie import MovieRecord, MovieRepository
from app.repositories.session import SessionRepository
from app.repositories.ticket import TicketRepository
from app.schemas.movie import MovieCreate, MovieUpdate
from app.services.exceptions import NotFoundError


class MovieService:
    def __init__(
        self,
        movie_repo: MovieRepository,
        session_repo: SessionRepository,
        ticket_repo: TicketRepository,
    ):
        self.movie_repo = movie_repo
        self.session_repo = session_repo
        self.ticket_repo = ticket_repo

    async def get_movies(self) -> list[MovieRecord]:
        return await self.movie_repo.get_all()

    async def get_movie(self, movie_id: int) -> MovieRecord:
        movie = await self.movie_repo.get_by_id(movie_id)
        if not movie:
            raise NotFoundError(f"Фильм с id {movie_id} не найден")
        return movie

    async def create_movie(self, data: MovieCreate) -> MovieRecord:
        return await self.movie_repo.create(data)

    async def update_movie(self, movie_id: int, data: MovieUpdate) -> MovieRecord:
        movie = await self.movie_repo.update(movie_id, data)
        if not movie:
            raise NotFoundError(f"Фильм с id {movie_id} не найден")
        return movie

    async def delete_movie(self, movie_id: int) -> None:
        movie = await self.movie_repo.get_by_id(movie_id)
        if not movie:
            raise NotFoundError(f"Фильм с id {movie_id} не найден")

        deleted_session_ids = await self.session_repo.delete_by_movie_id(movie_id)
        for session_id in deleted_session_ids:
            await self.ticket_repo.delete_by_session_id(session_id)

        await self.movie_repo.delete(movie_id)
