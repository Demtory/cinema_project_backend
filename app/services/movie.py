from app.models.movie import Movie
from app.repositories.movie import MovieRepository
from app.schemas.movie import MovieCreate, MovieUpdate
from app.core.exceptions import NotFoundError


class MovieService:
    def __init__(self, movie_repo: MovieRepository):
        self.movie_repo = movie_repo

    async def get_movies(self) -> list[Movie]:
        return await self.movie_repo.get_all()

    async def get_movie(self, movie_id: int) -> Movie:
        movie = await self.movie_repo.get_by_id(movie_id)
        if not movie:
            raise NotFoundError(f"Фильм с id {movie_id} не найден")
        return movie

    async def create_movie(self, data: MovieCreate) -> Movie:
        return await self.movie_repo.create(data)

    async def update_movie(self, movie_id: int, data: MovieUpdate) -> Movie:
        movie = await self.movie_repo.update(movie_id, data)
        if not movie:
            raise NotFoundError(f"Фильм с id {movie_id} не найден")
        return movie

    async def delete_movie(self, movie_id: int) -> None:
        deleted = await self.movie_repo.delete(movie_id)
        if not deleted:
            raise NotFoundError(f"Фильм с id {movie_id} не найден")
