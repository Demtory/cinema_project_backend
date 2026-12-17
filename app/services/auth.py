from app.core.exceptions import ConflictError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    async def register(self, data: UserCreate) -> User:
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

    async def login(self, username: str, password: str) -> dict:
        user = await self.user_repo.get_by_username(username.strip())
        if not user or not await verify_password(password, user.hashed_password):
            raise UnauthorizedError("Неверный логин или пароль")

        access_token = create_access_token(
            {
                "sub": user.username,
                "user_id": user.id,
                "role": user.role,
            }
        )
        return {
            "access_token": access_token,
            "token_type": "bearer",
        }
