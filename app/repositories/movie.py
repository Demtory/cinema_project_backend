from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.movie import Movie
from app.schemas.movie import MovieCreate, MovieUpdate


class MovieRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(self) -> list[Movie]:
        result = await self.db.scalars(select(Movie).order_by(Movie.id))
        return list(result.all())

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
