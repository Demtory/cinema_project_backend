from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class MovieBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(default="", max_length=2000)
    duration_minutes: int = Field(..., gt=0, le=600)
    genre: str = Field(..., min_length=1, max_length=100)
    release_year: int = Field(..., ge=1888, le=2100)


class MovieCreate(MovieBase):
    pass


class MovieUpdate(MovieBase):
    pass


class MovieResponse(MovieBase):
    id: int
    imdb_id: str | None = None
    imdb_rating: float | None = None
    poster_key: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
