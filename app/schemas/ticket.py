from datetime import datetime
from decimal import Decimal
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field


class DiscountType(str, Enum):
    NONE = "none"
    STUDENT = "student"
    CHILD = "child"
    SENIOR = "senior"


class TicketStatus(str, Enum):
    BOOKED = "booked"
    CANCELLED = "cancelled"


class TicketCreate(BaseModel):
    session_id: int = Field(..., ge=1)
    seat_number: int = Field(..., ge=1)
    discount_type: DiscountType = DiscountType.NONE
    user_id: int = Field(default=1, ge=1)


class TicketUpdate(BaseModel):
    seat_number: int = Field(..., ge=1)
    discount_type: DiscountType = DiscountType.NONE
    status: TicketStatus = TicketStatus.BOOKED


class TicketResponse(BaseModel):
    id: int
    session_id: int
    user_id: int
    seat_number: int
    discount_type: DiscountType
    final_price: Decimal
    status: TicketStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PriceCalculationRequest(BaseModel):
    session_id: int = Field(..., ge=1)
    discount_type: DiscountType = DiscountType.NONE


class PriceCalculationResponse(BaseModel):
    session_id: int
    base_price: Decimal
    is_weekend: bool
    weekend_surcharge_percent: int
    discount_type: DiscountType
    discount_percent: int
    final_price: Decimal
