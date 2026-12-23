
from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.ticket import Ticket
from app.services.sla_service import calculate_sla_status


router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"]
)


@router.get("/summary")
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Get tickets according to the user's role
    query = db.query(Ticket)

    if current_user.role == "Employee":
        query = query.filter(
            Ticket.requester_id == current_user.id
        )

    elif current_user.role == "Support Agent":
        query = query.filter(
            Ticket.assignee_id == current_user.id
        )

    # Administrator can see all tickets
    tickets = query.all()

    # Initialize dashboard counters
    summary = {
        "total_tickets": len(tickets),
        "open_tickets": 0,
        "assigned_tickets": 0,
        "in_progress_tickets": 0,
        "resolved_tickets": 0,
        "closed_tickets": 0,
        "due_soon_tickets": 0,
        "overdue_tickets": 0
    }

    current_time = datetime.utcnow()

    # Calculate ticket and SLA statistics
    for ticket in tickets:

        if ticket.status == "Open":
            summary["open_tickets"] += 1

        elif ticket.status == "Assigned":
            summary["assigned_tickets"] += 1

        elif ticket.status == "In Progress":
            summary["in_progress_tickets"] += 1

        elif ticket.status == "Resolved":
            summary["resolved_tickets"] += 1

        elif ticket.status == "Closed":
            summary["closed_tickets"] += 1

        sla_status = calculate_sla_status(
            created_at=ticket.created_at,
            due_at=ticket.due_at,
            status=ticket.status,
            current_time=current_time
        )

        if sla_status == "Due Soon":
            summary["due_soon_tickets"] += 1

        elif sla_status == "Overdue":
            summary["overdue_tickets"] += 1

    return {
        "user_name": current_user.name,
        "user_role": current_user.role,
        "summary": summary
    }
