from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Literal

class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: str = Field(min_length=3, max_length=255)

class PayeeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    category: Literal["cook", "cleaner", "driver", "dog-walker", "rent", "electricity", "other"] = "other"

class ObligationCreate(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    amount: float = Field(gt=0)
    currency: str = Field(default="INR", min_length=3, max_length=3)
    due_day: int = Field(ge=1, le=31)
    payee_id: int | None = None
    remind_days_before: list[int] = Field(default_factory=lambda: [3, 1, 0])
    active: bool = True

class PayResponse(BaseModel):
    status: str

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
class PayeeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    category: str
class ObligationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    amount: float
    currency: str
    due_day: int
    payee_id: int | None
    remind_days_before: list
    active: bool
