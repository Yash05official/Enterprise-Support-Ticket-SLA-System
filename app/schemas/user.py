
from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict


# Information required when creating a user
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str


# Information allowed when updating a user
class UserUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    role: str | None = None
    is_active: bool | None = None


# Information returned when displaying a user
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
