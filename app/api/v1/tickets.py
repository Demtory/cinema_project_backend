from fastapi import APIRouter, Depends, Query, Response, status

from app.core.depends import get_current_user, get_ticket_service
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.ticket import TicketCreate, TicketResponse, TicketStatus, TicketUpdate
from app.schemas.user import UserRole
from app.services.ticket import TicketService

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.get("", response_model=PaginatedResponse[TicketResponse])
async def get_tickets(
    session_id: int | None = Query(default=None, ge=1),
    status_filter: TicketStatus | None = Query(default=None, alias="status"),
    user_id: int | None = Query(default=None, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    service: TicketService = Depends(get_ticket_service),
):
    return await service.get_tickets(
        current_user_id=current_user.id,
        is_admin=current_user.role == UserRole.ADMIN.value,
        session_id=session_id,
        status=status_filter,
        user_id=user_id,
        limit=limit,
        offset=offset,
    )


@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    service: TicketService = Depends(get_ticket_service),
):
    return await service.get_ticket(
        ticket_id,
        current_user_id=current_user.id,
        is_admin=current_user.role == UserRole.ADMIN.value,
    )


@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    data: TicketCreate,
    current_user: User = Depends(get_current_user),
    service: TicketService = Depends(get_ticket_service),
):
    return await service.book_ticket(data, user_id=current_user.id)


@router.put("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: int,
    data: TicketUpdate,
    current_user: User = Depends(get_current_user),
    service: TicketService = Depends(get_ticket_service),
):
    return await service.update_ticket(
        ticket_id=ticket_id,
        data=data,
        current_user_id=current_user.id,
        is_admin=current_user.role == UserRole.ADMIN.value,
    )


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_ticket(
    ticket_id: int,
    current_user: User = Depends(get_current_user),
    service: TicketService = Depends(get_ticket_service),
):
    await service.delete_ticket(
        ticket_id,
        current_user_id=current_user.id,
        is_admin=current_user.role == UserRole.ADMIN.value,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
