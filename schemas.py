

from pydantic import BaseModel, EmailStr, Field

class UserCreate(BaseModel):
    full_name: str = Field(min_length=1)
    email: EmailStr
    age: int = Field(ge=0, le=120)

class AccountCreate(BaseModel):
    user_id: int
    amount: int


class TransferCreate(BaseModel):
    from_account_id: int
    to_account_id: int
    amount: int = Field(gt=0)