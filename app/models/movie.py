from sqlalchemy import Column, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Movie(Base):
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=False, default="")
    duration_minutes = Column(Integer, nullable=False)
    genre = Column(String(100), nullable=False, index=True)
    release_year = Column(Integer, nullable=False, index=True)
    imdb_id = Column(String(50), nullable=True)
    imdb_rating = Column(Float, nullable=True)
    poster_key = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    sessions = relationship(
        "Session",
        back_populates="movie",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
