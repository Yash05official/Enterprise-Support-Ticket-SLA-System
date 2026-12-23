
from datetime import datetime
from pydantic import BaseModel, ConfigDict


# Allowed ticket categories
TICKET_CATEGORIES = [
    "Hardware",
    "Software",
    "Network",
    "Account Access",
    "Other"
]


# Allowed ticket priorities
TICKET_PRIORITIES = [
    "Low",
    "Medium",
    "High",
    "Critical"
]


# Allowed ticket statuses
TICKET_STATUSES = [
    "Open",
    "Assigned",
    "In Progress",
    "Resolved",
    "Closed",
    "Reopened"
]


# Information required to create a ticket
class TicketCreate(BaseModel):
    title: str
    description: str
    category: str
    priority: str


# Information required to assign a ticket
class TicketAssign(BaseModel):
    agent_id: int


# Information required to update ticket status
class TicketStatusUpdate(BaseModel):
    status: str


# Information required to add a comment
class CommentCreate(BaseModel):
    body: str


# Ticket information returned by the API
class TicketResponse(BaseModel):
    id: int
    ticket_number: str
    title: str
    description: str
    category: str
    priority: str
    status: str
    requester_id: int
    assignee_id: int | None
    due_at: datetime
    created_at: datetime
    updated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


# Comment information returned by the API
class CommentResponse(BaseModel):
    id: int
    ticket_id: int
    author_id: int
    body: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
