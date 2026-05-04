from pydantic import BaseModel, EmailStr, constr, Field
from typing import Optional

class User(BaseModel):
    username: str
    age: int = Field(..., gt=18, description="Age must be greater than 18")
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=16, description="Password must be at least 8 characters and at most 16 characters long")
    phone: Optional[str] = 'Unknown'