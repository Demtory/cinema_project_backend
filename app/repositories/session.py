from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.session import Session
from app.schemas.session import SessionCreate, SessionUpdate


class SessionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(
        self,
        movie_id: int | None = None,
        hall_name: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[Session], int]:
        conditions = []

        if movie_id is not None:
            conditions.append(Session.movie_id == movie_id)
        if hall_name:
            conditions.append(func.lower(Session.hall_name) == hall_name.lower())
        if date_from is not None:
            conditions.append(Session.start_time >= date_from)
        if date_to is not None:
            conditions.append(Session.start_time <= date_to)

        total = await self.db.scalar(
            select(func.count(Session.id)).where(*conditions)
        )
        stmt = (
            select(Session)
            .where(*conditions)
            .order_by(Session.start_time, Session.id)
            .offset(offset)
            .limit(limit)
        )
        result = await self.db.scalars(stmt)
        return list(result.all()), total or 0

    async def get_by_id(self, session_id: int) -> Session | None:
        return await self.db.get(Session, session_id)

    async def get_by_hall(self, hall_name: str) -> list[Session]:
        stmt = (
            select(Session)
            .options(selectinload(Session.movie))
            .where(func.lower(Session.hall_name) == hall_name.lower())
        )
        result = await self.db.scalars(stmt)
        return list(result.all())

    async def create(self, data: SessionCreate) -> Session:
        session = Session(**data.model_dump())
        self.db.add(session)
        await self.db.commit()
        await self.db.refresh(session)
        return session

    async def update(self, session_id: int, data: SessionUpdate) -> Session | None:
        session = await self.db.get(Session, session_id)
        if not session:
            return None

        for field_name, value in data.model_dump().items():
            setattr(session, field_name, value)

        await self.db.commit()
        await self.db.refresh(session)
        return session

    async def delete(self, session_id: int) -> bool:
        session = await self.db.get(Session, session_id)
        if not session:
            return False

        await self.db.delete(session)
        await self.db.commit()
        return True
