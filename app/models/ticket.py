
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)

    ticket_number = Column(String(30), unique=True, nullable=False, index=True)

    title = Column(String(200), nullable=False)

    description = Column(Text, nullable=False)

    category = Column(String(50), nullable=False)

    priority = Column(String(20), nullable=False)

    status = Column(String(30), default="Open", nullable=False, index=True)

    requester_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    assignee_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True,
        index=True
    )

    due_at = Column(DateTime, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    # Employee who created the ticket
    requester = relationship(
        "User",
        foreign_keys=[requester_id],
        back_populates="requested_tickets"
    )

    # Support agent assigned to the ticket
    assignee = relationship(
        "User",
        foreign_keys=[assignee_id],
        back_populates="assigned_tickets"
    )

    # Ticket comments
    comments = relationship(
        "Comment",
        back_populates="ticket"
    )

    # Ticket audit events
    events = relationship(
        "TicketEvent",
        back_populates="ticket"
    )
