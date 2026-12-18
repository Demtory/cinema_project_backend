from app.core.exceptions import MovieNotFoundException
from app.models.movie import Movie
from app.repositories.movie import MovieRepository
from app.schemas.movie import MovieCreate, MovieUpdate


class MovieService:
    def __init__(self, movie_repo: MovieRepository):
        self.movie_repo = movie_repo

    async def get_movies(
        self,
        genre: str | None = None,
        release_year: int | None = None,
        min_rating: float | None = None,
        search: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> dict:
        clean_genre = genre.strip() if genre and genre.strip() else None
        clean_search = search.strip() if search and search.strip() else None
        items, total = await self.movie_repo.get_all(
            genre=clean_genre,
            release_year=release_year,
            min_rating=min_rating,
            search=clean_search,
            limit=limit,
            offset=offset,
        )
        return {
            "items": items,
            "total": total,
            "limit": limit,
            "offset": offset,
        }

    async def get_movie(self, movie_id: int) -> Movie:
        movie = await self.movie_repo.get_by_id(movie_id)
        if not movie:
            raise MovieNotFoundException(movie_id)
        return movie

    async def create_movie(self, data: MovieCreate) -> Movie:
        return await self.movie_repo.create(data)

    async def update_movie(self, movie_id: int, data: MovieUpdate) -> Movie:
        movie = await self.movie_repo.update(movie_id, data)
        if not movie:
            raise MovieNotFoundException(movie_id)
        return movie

    async def delete_movie(self, movie_id: int) -> None:
        deleted = await self.movie_repo.delete(movie_id)
        if not deleted:
            raise MovieNotFoundException(movie_id)
