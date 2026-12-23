
from pydantic import BaseModel, EmailStr


# Information required for user login
class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# Response returned after successful login
class TokenResponse(BaseModel):
    access_token: str
    token_type: str


# Information about the currently logged-in user
class CurrentUserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    is_active: bool
