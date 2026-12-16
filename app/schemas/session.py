from datetime import datetime, timezone
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, field_validator


class SessionBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    movie_id: int = Field(..., ge=1)
    hall_name: str = Field(..., min_length=1, max_length=100)
    start_time: datetime
    base_price: Decimal = Field(..., gt=0, max_digits=10, decimal_places=2)
    total_seats: int = Field(..., ge=1, le=500)

    @field_validator("start_time")
    @classmethod
    def ensure_utc(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)


class SessionCreate(SessionBase):
    pass


class SessionUpdate(SessionBase):
    pass


class SessionResponse(SessionBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SessionSeatsResponse(BaseModel):
    session_id: int
    total_seats: int
    booked_seats: list[int]
    available_seats: list[int]
    available_count: int
