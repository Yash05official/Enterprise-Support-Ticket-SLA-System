
from sqlalchemy.orm import Session

from app.models.user import User
from app.dependencies import verify_password, create_access_token


def authenticate_user(
    db: Session,
    email: str,
    password: str
):
    # Find the user using their email
    user = db.query(User).filter(
        User.email == email
    ).first()

    # Check whether the user exists and is active
    if user is None or not user.is_active:
        return None

    # Verify the entered password
    if not verify_password(password, user.password_hash):
        return None

    return user


def create_user_token(user: User):
    # Generate a JWT token for the authenticated user
    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
