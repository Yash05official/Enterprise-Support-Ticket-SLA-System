
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User

from app.schemas.auth import (
    LoginRequest,
    TokenResponse,
    CurrentUserResponse
)

from app.services.auth_service import (
    authenticate_user,
    create_user_token
)


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


# Login API
@router.post("/login", response_model=TokenResponse)
def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    user = authenticate_user(
        db,
        login_data.email,
        login_data.password
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    return create_user_token(user)


# Get currently logged-in user
@router.get("/me", response_model=CurrentUserResponse)
def get_me(
    current_user: User = Depends(get_current_user)
):
    return current_user
