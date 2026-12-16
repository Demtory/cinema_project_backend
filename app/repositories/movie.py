from dataclasses import dataclass, field
from datetime import datetime, timezone

from app.schemas.movie import MovieCreate, MovieUpdate


@dataclass
class MovieRecord:
    id: int
    title: str
    description: str
    duration_minutes: int
    genre: str
    release_year: int
    imdb_id: str | None = None
    imdb_rating: float | None = None
    poster_key: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class MovieRepository:
    def __init__(self):
        self._items: dict[int, MovieRecord] = {}
        self._next_id = 1

    async def get_all(self) -> list[MovieRecord]:
        return list(self._items.values())

    async def get_by_id(self, movie_id: int) -> MovieRecord | None:
        return self._items.get(movie_id)

    async def create(self, data: MovieCreate) -> MovieRecord:
        movie = MovieRecord(
            id=self._next_id,
            title=data.title,
            description=data.description,
            duration_minutes=data.duration_minutes,
            genre=data.genre,
            release_year=data.release_year,
        )
        self._items[movie.id] = movie
        self._next_id += 1
        return movie

    async def update(self, movie_id: int, data: MovieUpdate) -> MovieRecord | None:
        movie = self._items.get(movie_id)
        if not movie:
            return None

        movie.title = data.title
        movie.description = data.description
        movie.duration_minutes = data.duration_minutes
        movie.genre = data.genre
        movie.release_year = data.release_year
        return movie

    async def delete(self, movie_id: int) -> bool:
        return self._items.pop(movie_id, None) is not None

    def clear(self) -> None:
        self._items.clear()
        self._next_id = 1
