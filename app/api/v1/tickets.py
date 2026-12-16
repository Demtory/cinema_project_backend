from fastapi import APIRouter, Depends, Response, status

from app.core.depends import get_ticket_service
from app.schemas.ticket import (
    PriceCalculationRequest,
    PriceCalculationResponse,
    TicketCreate,
    TicketResponse,
    TicketUpdate,
)
from app.services.ticket import TicketService

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.get("", response_model=list[TicketResponse])
async def get_tickets(service: TicketService = Depends(get_ticket_service)):
    return await service.get_tickets()


@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(
    ticket_id: int,
    service: TicketService = Depends(get_ticket_service),
):
    return await service.get_ticket(ticket_id)


@router.post("/calculate-price", response_model=PriceCalculationResponse)
async def calculate_ticket_price(
    data: PriceCalculationRequest,
    service: TicketService = Depends(get_ticket_service),
):
    return await service.calculate_price(
        session_id=data.session_id,
        discount_type=data.discount_type,
    )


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
