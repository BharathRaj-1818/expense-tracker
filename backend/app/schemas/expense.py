from pydantic import BaseModel
from datetime import date
from typing import Optional

class ExpenseCreate(BaseModel):
    amount: float
    category: str
    description: Optional[str] = None
    date: date

class ExpenseOut(ExpenseCreate):
    id: int
    owner_id: int

    class Config:
        from_attributes = True
