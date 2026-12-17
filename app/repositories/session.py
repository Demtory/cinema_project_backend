from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.session import Session
from app.schemas.session import SessionCreate, SessionUpdate


class SessionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(self) -> list[Session]:
        result = await self.db.scalars(
            select(Session).order_by(Session.start_time, Session.id)
        )
        return list(result.all())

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
