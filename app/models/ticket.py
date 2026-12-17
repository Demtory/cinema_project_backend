from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, Numeric, String, text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(
        Integer,
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    seat_number = Column(Integer, nullable=False)
    discount_type = Column(String(20), nullable=False, default="none")
    final_price = Column(Numeric(10, 2), nullable=False)
    status = Column(String(20), nullable=False, default="booked", index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    session = relationship("Session", back_populates="tickets")
    user = relationship("User", back_populates="tickets")

    __table_args__ = (
        Index(
            "uq_tickets_session_seat_booked",
            "session_id",
            "seat_number",
            unique=True,
            postgresql_where=text("status = 'booked'"),
        ),
    )
