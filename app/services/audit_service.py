
from sqlalchemy.orm import Session

from app.models.ticket_event import TicketEvent


def record_ticket_event(
    db: Session,
    ticket_id: int,
    actor_id: int,
    event_type: str,
    old_value=None,
    new_value=None
):
    # Create a new audit history record
    event = TicketEvent(
        ticket_id=ticket_id,
        actor_id=actor_id,
        event_type=event_type,
        old_value=str(old_value) if old_value is not None else None,
        new_value=str(new_value) if new_value is not None else None
    )

    # Save the event in the database
    db.add(event)

    return event
