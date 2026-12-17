from fastapi import APIRouter, Depends, Query, Response, status

from app.core.depends import get_ticket_service
from app.schemas.common import PaginatedResponse
from app.schemas.ticket import TicketCreate, TicketResponse, TicketStatus, TicketUpdate
from app.services.ticket import TicketService

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.get("", response_model=PaginatedResponse[TicketResponse])
async def get_tickets(
    session_id: int | None = Query(default=None, ge=1),
    status_filter: TicketStatus | None = Query(default=None, alias="status"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    service: TicketService = Depends(get_ticket_service),
):
    return await service.get_tickets(
        session_id=session_id,
        status=status_filter,
        limit=limit,
        offset=offset,
    )


@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(
    ticket_id: int,
    service: TicketService = Depends(get_ticket_service),
):
    return await service.get_ticket(ticket_id)


@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    data: TicketCreate,
    service: TicketService = Depends(get_ticket_service),
):
    return await service.book_ticket(data)


@router.put("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: int,
    data: TicketUpdate,
    service: TicketService = Depends(get_ticket_service),
):
    return await service.update_ticket(ticket_id, data)


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_ticket(
    ticket_id: int,
    service: TicketService = Depends(get_ticket_service),
):
    await service.delete_ticket(ticket_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
