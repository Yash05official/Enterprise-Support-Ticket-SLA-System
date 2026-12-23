
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.ticket import Ticket
from app.models.comment import Comment

from app.services.sla_service import calculate_sla_deadline
from app.services.audit_service import record_ticket_event


# Create a new support ticket
def create_ticket(db: Session, ticket_data, current_user: User):
    ticket_number = (
        f"TKT-{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}"
    )

    created_at = datetime.utcnow()

    due_at = calculate_sla_deadline(
        ticket_data.priority,
        created_at
    )

    ticket = Ticket(
        ticket_number=ticket_number,
        title=ticket_data.title,
        description=ticket_data.description,
        category=ticket_data.category,
        priority=ticket_data.priority,
        status="Open",
        requester_id=current_user.id,
        due_at=due_at,
        created_at=created_at
    )

    db.add(ticket)
    db.flush()

    record_ticket_event(
        db=db,
        ticket_id=ticket.id,
        actor_id=current_user.id,
        event_type="Ticket Created",
        new_value=ticket_number
    )

    db.commit()
    db.refresh(ticket)

    return ticket


# Assign or reassign a ticket to a Support Agent
def assign_ticket(db: Session, ticket_id: int, agent_id: int, current_user: User):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    agent = db.query(User).filter(
        User.id == agent_id,
        User.role == "Support Agent",
        User.is_active == True
    ).first()

    if agent is None:
        raise HTTPException(
            status_code=400,
            detail="Active Support Agent not found"
        )

    old_assignee = ticket.assignee_id

    ticket.assignee_id = agent.id

    if ticket.status in ["Open", "Reopened"]:
        old_status = ticket.status
        ticket.status = "Assigned"

        record_ticket_event(
            db=db,
            ticket_id=ticket.id,
            actor_id=current_user.id,
            event_type="Status Updated",
            old_value=old_status,
            new_value="Assigned"
        )

    record_ticket_event(
        db=db,
        ticket_id=ticket.id,
        actor_id=current_user.id,
        event_type="Ticket Reassigned" if old_assignee else "Ticket Assigned",
        old_value=old_assignee,
        new_value=agent.id
    )

    db.commit()
    db.refresh(ticket)

    return ticket


# Update ticket status
def update_ticket_status(db: Session, ticket_id: int, new_status: str, current_user: User):
    allowed_statuses = [
        "Open",
        "Assigned",
        "In Progress",
        "Resolved",
        "Closed",
        "Reopened"
    ]

    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid ticket status"
        )

    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    old_status = ticket.status
    ticket.status = new_status

    record_ticket_event(
        db=db,
        ticket_id=ticket.id,
        actor_id=current_user.id,
        event_type="Status Updated",
        old_value=old_status,
        new_value=new_status
    )

    db.commit()
    db.refresh(ticket)

    return ticket


# Add a comment to a ticket
def add_ticket_comment(db: Session, ticket_id: int, comment_text: str, current_user: User):
    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    comment = Comment(
        ticket_id=ticket.id,
        author_id=current_user.id,
        body=comment_text
    )

    db.add(comment)

    record_ticket_event(
        db=db,
        ticket_id=ticket.id,
        actor_id=current_user.id,
        event_type="Comment Added",
        new_value="Comment added"
    )

    db.commit()
    db.refresh(comment)

    return comment
