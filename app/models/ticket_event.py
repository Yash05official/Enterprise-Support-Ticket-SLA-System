
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class TicketEvent(Base):
    __tablename__ = "ticket_events"

    id = Column(Integer, primary_key=True, index=True)

    ticket_id = Column(
        Integer,
        ForeignKey("tickets.id"),
        nullable=False
    )

    actor_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    event_type = Column(String(50), nullable=False)

    old_value = Column(Text, nullable=True)

    new_value = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    ticket = relationship(
        "Ticket",
        back_populates="events"
    )
