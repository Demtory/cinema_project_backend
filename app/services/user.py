from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import hash_password
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate, UserRole, UserUpdate


class UserService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def get_users(
        self,
        role: UserRole | None = None,
        search: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> dict:
        clean_search = search.strip() if search and search.strip() else None
        items, total = await self.user_repo.get_all(
            role=role.value if role is not None else None,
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

    async def get_user(self, user_id: int) -> User:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundError(f"Пользователь с id {user_id} не найден")
        return user

    async def create_user(self, data: UserCreate) -> User:
        if await self.user_repo.get_by_email(data.email):
            raise ConflictError("Пользователь с таким email уже зарегистрирован")
        if await self.user_repo.get_by_username(data.username):
            raise ConflictError("Пользователь с таким username уже зарегистрирован")

        hashed = await hash_password(data.password)
        return await self.user_repo.create(
            username=data.username,
            email=data.email,
            hashed_password=hashed,
            role="user",
        )

    async def update_user(self, user_id: int, data: UserUpdate) -> User:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundError(f"Пользователь с id {user_id} не найден")

        by_email = await self.user_repo.get_by_email(data.email)
        if by_email and by_email.id != user_id:
            raise ConflictError("Пользователь с таким email уже зарегистрирован")

        by_username = await self.user_repo.get_by_username(data.username)
        if by_username and by_username.id != user_id:
            raise ConflictError("Пользователь с таким username уже зарегистрирован")

        hashed = await hash_password(data.password) if data.password is not None else None
        updated = await self.user_repo.update(
            user_id=user_id,
            username=data.username,
            email=data.email,
            hashed_password=hashed,
            role=data.role.value if data.role is not None else None,
        )
        if not updated:
            raise NotFoundError(f"Пользователь с id {user_id} не найден")
        return updated

    async def delete_user(self, user_id: int) -> None:
        deleted = await self.user_repo.delete(user_id)
        if not deleted:
            raise NotFoundError(f"Пользователь с id {user_id} не найден")
