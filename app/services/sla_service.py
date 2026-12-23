
from datetime import datetime, timedelta


# SLA time limits for different ticket priorities
SLA_HOURS = {
    "Critical": 4,
    "High": 24,
    "Medium": 48,
    "Low": 72
}


# Calculate the SLA deadline when a ticket is created
def calculate_sla_deadline(priority: str, created_at=None):

    if priority not in SLA_HOURS:
        raise ValueError("Invalid ticket priority")

    if created_at is None:
        created_at = datetime.utcnow()

    deadline = created_at + timedelta(
        hours=SLA_HOURS[priority]
    )

    return deadline


# Calculate the current SLA status of a ticket
def calculate_sla_status(
    created_at: datetime,
    due_at: datetime,
    status: str,
    current_time=None
):

    if status in ["Resolved", "Closed"]:
        return "Completed"

    if current_time is None:
        current_time = datetime.utcnow()

    # Check whether the deadline has passed
    if current_time >= due_at:
        return "Overdue"

    # Calculate total SLA duration
    total_duration = (
        due_at - created_at
    ).total_seconds()

    # Calculate remaining SLA duration
    remaining_duration = (
        due_at - current_time
    ).total_seconds()

    # Calculate the final 25% of SLA time
    if remaining_duration <= total_duration * 0.25:
        return "Due Soon"

    return "On Track"
