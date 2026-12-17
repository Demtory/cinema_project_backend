from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.movie import Movie
from app.schemas.movie import MovieCreate, MovieUpdate


class MovieRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(
        self,
        genre: str | None = None,
        release_year: int | None = None,
        min_rating: float | None = None,
        search: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Movie], int]:
        conditions = []

        if genre:
            conditions.append(func.lower(Movie.genre) == genre.lower())
        if release_year is not None:
            conditions.append(Movie.release_year == release_year)
        if min_rating is not None:
            conditions.append(Movie.imdb_rating >= min_rating)
        if search:
            conditions.append(Movie.title.ilike(f"%{search}%"))

        total = await self.db.scalar(
            select(func.count(Movie.id)).where(*conditions)
        )
        stmt = (
            select(Movie)
            .where(*conditions)
            .order_by(Movie.id)
            .offset(offset)
            .limit(limit)
        )
        result = await self.db.scalars(stmt)
        return list(result.all()), total or 0

    async def get_by_id(self, movie_id: int) -> Movie | None:
        return await self.db.get(Movie, movie_id)

    async def create(self, data: MovieCreate) -> Movie:
        movie = Movie(**data.model_dump())
        self.db.add(movie)
        await self.db.commit()
        await self.db.refresh(movie)
        return movie

    async def update(self, movie_id: int, data: MovieUpdate) -> Movie | None:
        movie = await self.db.get(Movie, movie_id)
        if not movie:
            return None

        for field_name, value in data.model_dump().items():
            setattr(movie, field_name, value)

        await self.db.commit()
        await self.db.refresh(movie)
        return movie

    async def delete(self, movie_id: int) -> bool:
        movie = await self.db.get(Movie, movie_id)
        if not movie:
            return False

        await self.db.delete(movie)
        await self.db.commit()
        return True
