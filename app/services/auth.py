from datetime import datetime, timezone

from app.core.exceptions import (
    EmailAlreadyExistsException,
    ForbiddenException,
    InvalidCredentialsException,
    InvalidTokenException,
    RefreshTokenRevokedException,
    TokenExpiredException,
    UsernameAlreadyExistsException,
)
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories.refresh_token import RefreshTokenRepository
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate


class AuthService:
    def __init__(
        self,
        user_repo: UserRepository,
        refresh_token_repo: RefreshTokenRepository,
    ):
        self.user_repo = user_repo
        self.refresh_token_repo = refresh_token_repo

    async def _issue_token_pair(self, user: User) -> dict:
        token_data = {
            "sub": user.username,
            "user_id": user.id,
            "role": user.role,
        }
        access_token = create_access_token(token_data)
        refresh_token, jti, expires_at = create_refresh_token(token_data)
        await self.refresh_token_repo.create(
            jti=jti,
            user_id=user.id,
            expires_at=expires_at,
        )
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }

    async def register(self, data: UserCreate) -> User:
        if await self.user_repo.get_by_email(data.email):
            raise EmailAlreadyExistsException(data.email)
        if await self.user_repo.get_by_username(data.username):
            raise UsernameAlreadyExistsException(data.username)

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
            raise InvalidCredentialsException()

        return await self._issue_token_pair(user)

    async def refresh(self, refresh_token: str) -> dict:
        payload = decode_refresh_token(refresh_token)
        jti = payload["jti"]
        record = await self.refresh_token_repo.get_by_jti(jti)

        if not record:
            raise InvalidTokenException("Refresh-токен недействителен")
        if record.revoked:
            await self.refresh_token_repo.revoke_all_for_user(record.user_id)
            raise RefreshTokenRevokedException("Refresh-токен уже отозван")
        if record.expires_at <= datetime.now(timezone.utc):
            raise TokenExpiredException("Срок действия refresh-токена истёк")

        revoked_now = await self.refresh_token_repo.revoke_if_active(jti)
        if not revoked_now:
            await self.refresh_token_repo.revoke_all_for_user(record.user_id)
            raise RefreshTokenRevokedException("Refresh-токен уже использован")

        user = await self.user_repo.get_by_id(record.user_id)
        if not user:
            raise InvalidTokenException("Пользователь не найден")

        return await self._issue_token_pair(user)

    async def logout(self, refresh_token: str, current_user_id: int) -> None:
        payload = decode_refresh_token(refresh_token)
        jti = payload["jti"]
        record = await self.refresh_token_repo.get_by_jti(jti)

        if not record:
            raise InvalidTokenException("Refresh-токен недействителен")
        if record.user_id != current_user_id:
            raise ForbiddenException("Нельзя отозвать чужой refresh-токен")

        revoked_now = await self.refresh_token_repo.revoke_if_active(jti)
        if not revoked_now:
            raise RefreshTokenRevokedException("Refresh-токен уже отозван")
