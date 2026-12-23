from app.models.comment import Comment
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models.user import User
from app.models.ticket import Ticket

from app.schemas.ticket import (
    TicketCreate,
    TicketAssign,
    TicketStatusUpdate,
    TicketResponse,
    CommentCreate,
    CommentResponse
)

from app.services.ticket_service import (
    create_ticket,
    assign_ticket,
    update_ticket_status,
    add_ticket_comment
)


router = APIRouter(
    prefix="/api/tickets",
    tags=["Ticket Management"]
)


# Check whether the current user can access a ticket
def check_ticket_access(ticket, current_user):

    if current_user.role == "Administrator":
        return

    if (
        current_user.role == "Employee"
        and ticket.requester_id == current_user.id
    ):
        return

    if (
        current_user.role == "Support Agent"
        and ticket.assignee_id == current_user.id
    ):
        return

    raise HTTPException(
        status_code=403,
        detail="You do not have permission to access this ticket"
    )


# Create a new ticket
@router.post("/", response_model=TicketResponse)
def create_new_ticket(
    ticket_data: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role not in [
        "Employee",
        "Administrator"
    ]:
        raise HTTPException(
            status_code=403,
            detail="You cannot create tickets"
        )

    from app.schemas.ticket import (
        TICKET_CATEGORIES,
        TICKET_PRIORITIES
    )

    if ticket_data.category not in TICKET_CATEGORIES:
        raise HTTPException(
            status_code=400,
            detail="Invalid ticket category"
        )

    if ticket_data.priority not in TICKET_PRIORITIES:
        raise HTTPException(
            status_code=400,
            detail="Invalid ticket priority"
        )

    return create_ticket(
        db,
        ticket_data,
        current_user
    )


# View and filter tickets
@router.get("/", response_model=list[TicketResponse])
def get_tickets(
    status: str | None = Query(default=None),
    priority: str | None = Query(default=None),
    category: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    query = db.query(Ticket)

    if current_user.role == "Employee":
        query = query.filter(
            Ticket.requester_id == current_user.id
        )

    elif current_user.role == "Support Agent":
        query = query.filter(
            Ticket.assignee_id == current_user.id
        )

    if status:
        query = query.filter(Ticket.status == status)

    if priority:
        query = query.filter(Ticket.priority == priority)

    if category:
        query = query.filter(Ticket.category == category)

    return query.order_by(
        Ticket.created_at.desc()
    ).all()


# View one ticket
@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    check_ticket_access(ticket, current_user)

    return ticket


# Assign a ticket (Administrator only)
@router.post("/{ticket_id}/assign", response_model=TicketResponse)
def assign_existing_ticket(
    ticket_id: int,
    assignment: TicketAssign,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Administrator")
    )
):

    return assign_ticket(
        db,
        ticket_id,
        assignment.agent_id,
        current_user
    )



# Update ticket status
@router.patch("/{ticket_id}/status", response_model=TicketResponse)
def change_ticket_status(
    ticket_id: int,
    status_data: TicketStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id
    ).first()

    if ticket is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    # Employees can only reopen their own resolved or closed tickets
    if current_user.role == "Employee":
        if ticket.requester_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You cannot access this ticket"
            )

        if (
            ticket.status not in ["Resolved", "Closed"]
            or status_data.status != "Reopened"
        ):
            raise HTTPException(
                status_code=403,
                detail="Employees can only reopen their own resolved or closed tickets"
            )

    else:
        check_ticket_access(ticket, current_user)

    # Allowed ticket status transitions
    allowed_transitions = {
        "Open": ["Assigned"],
        "Assigned": ["In Progress"],
        "In Progress": ["Resolved"],
        "Resolved": ["Reopened"],
        "Closed": ["Reopened"],
        "Reopened": ["Assigned", "In Progress"]
    }

    if status_data.status not in allowed_transitions.get(
        ticket.status, []
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid ticket status transition"
        )

    return update_ticket_status(
        db,
        ticket_id,
        status_data.status,
        current_user
    )

# GET comments for a ticket
@router.get("/{ticket_id}/comments")
def get_ticket_comments(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    check_ticket_access(ticket, current_user)

    comments = db.query(Comment).filter(
        Comment.ticket_id == ticket_id
    ).order_by(Comment.created_at.asc()).all()

    return [
        {
            "id": comment.id,
            "body": comment.body,
            "author_id": comment.author_id,
            "author_name": comment.author.name,
            "created_at": comment.created_at.isoformat()
        }
        for comment in comments
    ]


# ADD a comment to a ticket
@router.post("/{ticket_id}/comments")
def create_ticket_comment(
    ticket_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    check_ticket_access(ticket, current_user)

    if not comment_data.body.strip():
        raise HTTPException(status_code=400, detail="Comment cannot be empty")

    comment = add_ticket_comment(
        db,
        ticket_id,
        comment_data.body.strip(),
        current_user
    )

    return {
        "message": "Comment added successfully",
        "id": comment.id,
        "body": comment.body,
        "author_id": comment.author_id,
        "author_name": current_user.name,
        "created_at": comment.created_at.isoformat()
    }
