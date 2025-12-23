from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ExpenseBase(BaseModel):
    amount: float
    category: str
    description: Optional[str] = None


class ExpenseCreate(ExpenseBase):
    pass


class Expense(ExpenseBase):
    id: int
    date: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class BudgetBase(BaseModel):
    category: str
    amount: float
    period: str = "monthly"


class BudgetCreate(BudgetBase):
    pass


class Budget(BudgetBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    message: str


class ForecastResponse(BaseModel):
    months: int
    predicted_spending: float
    current_spending: float
    savings_forecast: float

