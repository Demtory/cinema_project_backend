from fastapi import APIRouter, Depends, Response, status

from app.core.depends import get_session_service
from app.schemas.session import (
    SessionCreate,
    SessionResponse,
    SessionSeatsResponse,
    SessionUpdate,
)
from app.services.session import SessionService

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.get("", response_model=list[SessionResponse])
async def get_sessions(service: SessionService = Depends(get_session_service)):
    return await service.get_sessions()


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
    service: SessionService = Depends(get_session_service),
):
    return await service.create_session(data)


@router.put("/{session_id}", response_model=SessionResponse)
async def update_session(
    session_id: int,
    data: SessionUpdate,
    service: SessionService = Depends(get_session_service),
):
    return await service.update_session(session_id, data)


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(
    session_id: int,
    service: SessionService = Depends(get_session_service),
):
    await service.delete_session(session_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
