
from datetime import datetime, timedelta

from app.services.sla_service import (
    calculate_sla_deadline,
    calculate_sla_status
)


def test_critical_sla_deadline():
    created_at = datetime(2026, 1, 1, 10, 0, 0)

    deadline = calculate_sla_deadline(
        "Critical",
        created_at
    )

    assert deadline == created_at + timedelta(hours=4)


def test_high_sla_deadline():
    created_at = datetime(2026, 1, 1, 10, 0, 0)

    deadline = calculate_sla_deadline(
        "High",
        created_at
    )

    assert deadline == created_at + timedelta(hours=24)


def test_overdue_ticket():
    created_at = datetime(2026, 1, 1, 10, 0, 0)
    due_at = created_at + timedelta(hours=4)

    result = calculate_sla_status(
        created_at,
        due_at,
        "In Progress",
        current_time=due_at + timedelta(hours=1)
    )

    assert result == "Overdue"


def test_completed_ticket():
    created_at = datetime(2026, 1, 1, 10, 0, 0)
    due_at = created_at + timedelta(hours=4)

    result = calculate_sla_status(
        created_at,
        due_at,
        "Resolved"
    )

    assert result == "Completed"
