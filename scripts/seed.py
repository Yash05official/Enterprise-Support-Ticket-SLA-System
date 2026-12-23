
from datetime import datetime, timedelta

from app.database import Base, engine, SessionLocal
from app.models.user import User
from app.models.ticket import Ticket
from app.dependencies import hash_password
from app import models


# =====================================
# 1. CREATE DATABASE TABLES
# =====================================

Base.metadata.create_all(bind=engine)


# =====================================
# 2. CREATE SAMPLE USERS
# =====================================

def seed_database():

    db = SessionLocal()

    try:

        # Check whether sample data already exists
        existing_user = db.query(User).filter(
            User.email == "admin@supportdesk.com"
        ).first()

        if existing_user:
            print("Sample data already exists.")
            return

        # Create Administrator
        admin = User(
            name="System Administrator",
            email="admin@supportdesk.com",
            password_hash=hash_password("Admin@123"),
            role="Administrator",
            is_active=True
        )

        # Create Support Agents
        agent1 = User(
            name="Rahul Sharma",
            email="agent1@supportdesk.com",
            password_hash=hash_password("Agent@123"),
            role="Support Agent",
            is_active=True
        )

        agent2 = User(
            name="Priya Patil",
            email="agent2@supportdesk.com",
            password_hash=hash_password("Agent@123"),
            role="Support Agent",
            is_active=True
        )

        # Create Employees
        employee1 = User(
            name="Amit Verma",
            email="employee1@supportdesk.com",
            password_hash=hash_password("Employee@123"),
            role="Employee",
            is_active=True
        )

        employee2 = User(
            name="Sneha Kulkarni",
            email="employee2@supportdesk.com",
            password_hash=hash_password("Employee@123"),
            role="Employee",
            is_active=True
        )

        db.add_all([
            admin,
            agent1,
            agent2,
            employee1,
            employee2
        ])

        db.flush()


        # =====================================
        # 3. CREATE SAMPLE TICKETS
        # =====================================

        now = datetime.utcnow()

        tickets = [

            Ticket(
                ticket_number="TKT-SEED-001",
                title="Laptop Not Starting",
                description="The office laptop is not turning on.",
                category="Hardware",
                priority="High",
                status="Assigned",
                requester_id=employee1.id,
                assignee_id=agent1.id,
                created_at=now - timedelta(hours=2),
                due_at=now + timedelta(hours=22)
            ),

            Ticket(
                ticket_number="TKT-SEED-002",
                title="Software Installation Problem",
                description="Unable to install the required software.",
                category="Software",
                priority="Medium",
                status="In Progress",
                requester_id=employee2.id,
                assignee_id=agent2.id,
                created_at=now - timedelta(hours=10),
                due_at=now + timedelta(hours=38)
            ),

            Ticket(
                ticket_number="TKT-SEED-003",
                title="Internet Connection Issue",
                description="Internet connection is frequently disconnecting.",
                category="Network",
                priority="Critical",
                status="Open",
                requester_id=employee1.id,
                assignee_id=None,
                created_at=now - timedelta(hours=1),
                due_at=now + timedelta(hours=3)
            ),

            Ticket(
                ticket_number="TKT-SEED-004",
                title="Account Access Problem",
                description="Unable to access the company account.",
                category="Account Access",
                priority="Low",
                status="Resolved",
                requester_id=employee2.id,
                assignee_id=agent1.id,
                created_at=now - timedelta(hours=20),
                due_at=now + timedelta(hours=52)
            ),

            Ticket(
                ticket_number="TKT-SEED-005",
                title="Urgent Server Problem",
                description="The internal server is not responding.",
                category="Network",
                priority="Critical",
                status="Open",
                requester_id=employee1.id,
                assignee_id=None,
                created_at=now - timedelta(hours=8),
                due_at=now - timedelta(hours=4)
            )

        ]

        db.add_all(tickets)

        db.commit()

        print("Database seed completed successfully.")
        print("5 sample users and 5 sample tickets created.")

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


# =====================================
# 4. RUN SEED FUNCTION
# =====================================

if __name__ == "__main__":

    seed_database()
