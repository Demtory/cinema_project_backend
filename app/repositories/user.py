from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import (
    EmailAlreadyExistsException,
    UsernameAlreadyExistsException,
)
from app.models.user import User


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(
        self,
        role: str | None = None,
        search: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[User], int]:
        conditions = []
        if role:
            conditions.append(User.role == role)
        if search:
            pattern = f"%{search}%"
            conditions.append(
                or_(User.username.ilike(pattern), User.email.ilike(pattern))
            )

        total = await self.db.scalar(
            select(func.count(User.id)).where(*conditions)
        )
        stmt = (
            select(User)
            .where(*conditions)
            .order_by(User.id)
            .offset(offset)
            .limit(limit)
        )
        result = await self.db.scalars(stmt)
        return list(result.all()), total or 0

    async def get_by_id(self, user_id: int) -> User | None:
        return await self.db.get(User, user_id)

    async def get_by_username(self, username: str) -> User | None:
        stmt = select(User).where(func.lower(User.username) == username.lower())
        return await self.db.scalar(stmt)

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(func.lower(User.email) == email.lower())
        return await self.db.scalar(stmt)

    async def create(
        self,
        username: str,
        email: str,
        hashed_password: str,
        role: str = "user",
    ) -> User:
        user = User(
            username=username,
            email=email,
            hashed_password=hashed_password,
            role=role,
        )
        self.db.add(user)
        try:
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            err_text = str(exc.orig).lower()
            if "email" in err_text:
                raise EmailAlreadyExistsException(email)
            if "username" in err_text:
                raise UsernameAlreadyExistsException(username)
            raise
        await self.db.refresh(user)
        return user

    async def update(
        self,
        user_id: int,
        username: str,
        email: str,
        hashed_password: str | None = None,
        role: str | None = None,
    ) -> User | None:
        user = await self.db.get(User, user_id)
        if not user:
            return None

        user.username = username
        user.email = email
        if hashed_password is not None:
            user.hashed_password = hashed_password
        if role is not None:
            user.role = role

        try:
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            err_text = str(exc.orig).lower()
            if "email" in err_text:
                raise EmailAlreadyExistsException(email)
            if "username" in err_text:
                raise UsernameAlreadyExistsException(username)
            raise
        await self.db.refresh(user)
        return user

    async def delete(self, user_id: int) -> bool:
        user = await self.db.get(User, user_id)
        if not user:
            return False

        await self.db.delete(user)
        await self.db.commit()
        return True
