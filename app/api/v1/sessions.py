from datetime import datetime

from fastapi import APIRouter, Depends, Query, Response, status

from app.core.depends import get_current_user, get_session_service
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.session import (
    SessionCreate,
    SessionResponse,
    SessionSeatsResponse,
    SessionUpdate,
)
from app.services.session import SessionService

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.get("", response_model=PaginatedResponse[SessionResponse])
async def get_sessions(
    movie_id: int | None = Query(default=None, ge=1),
    hall_name: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    service: SessionService = Depends(get_session_service),
):
    return await service.get_sessions(
        movie_id=movie_id,
        hall_name=hall_name,
        date_from=date_from,
        date_to=date_to,
        limit=limit,
        offset=offset,
    )


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: int,
    service: SessionService = Depends(get_session_service),
):
    return await service.get_session(session_id)


@router.get("/{session_id}/seats", response_model=SessionSeatsResponse)
async def get_session_seats(
    session_id: int,
    service: SessionService = Depends(get_session_service),
):
    return await service.get_session_seats(session_id)


@router.post("", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    data: SessionCreate,
    _: User = Depends(get_current_user),
    service: SessionService = Depends(get_session_service),
):
    return await service.create_session(data)


@router.put("/{session_id}", response_model=SessionResponse)
async def update_session(
    session_id: int,
    data: SessionUpdate,
    _: User = Depends(get_current_user),
    service: SessionService = Depends(get_session_service),
):
    return await service.update_session(session_id, data)


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(
    session_id: int,
    _: User = Depends(get_current_user),
    service: SessionService = Depends(get_session_service),
):
    await service.delete_session(session_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
