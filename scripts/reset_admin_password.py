
from app.database import SessionLocal
from app.models.user import User
from app.dependencies import hash_password


def reset_admin_password():
    db = SessionLocal()

    try:
        admin = db.query(User).filter(
            User.email == "admin@supportdesk.com"
        ).first()

        if admin is None:
            print("Administrator account not found.")
            return

        admin.password_hash = hash_password("Admin@123")
        admin.is_active = True

        db.commit()

        print("Administrator password reset successfully!")
        print("Email: admin@supportdesk.com")
        print("Password: Admin@123")

    except Exception as error:
        db.rollback()
        print("Password reset failed:", error)

    finally:
        db.close()


if __name__ == "__main__":
    reset_admin_password()
