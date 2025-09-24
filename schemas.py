from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

# User registration request
class UserCreate(BaseModel):
    email: EmailStr
    password: str

# User login request
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# User response (without password)
class User(BaseModel):
    id: int
    email: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Token response
class Token(BaseModel):
    access_token: str
    token_type: str

# Token data
class TokenData(BaseModel):
    email: Optional[str] = None

# Random number response (updated to include user info)
class RandomNumberResponse(BaseModel):
    number: int
    message: str
    user_email: str

# User registration response
class UserCreateResponse(BaseModel):
    user: User
    access_token: str
    token_type: str
