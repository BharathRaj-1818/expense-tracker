from pydantic import BaseModel
from datetime import date
from typing import Optional

# Budget Schemas
class BudgetCreate(BaseModel):
    category: Optional[str] = None
    amount: float
    period: str = "monthly"
    start_date: date
    end_date: date

class BudgetOut(BudgetCreate):
    id: int
    user_id: int

    class Config:
        from_attributes = True

# Recurring Expense Schemas
class RecurringExpenseCreate(BaseModel):
    amount: float
    category: str
    description: Optional[str] = None
    frequency: str  # 'daily', 'weekly', 'monthly', 'yearly'
    next_due_date: date

class RecurringExpenseOut(RecurringExpenseCreate):
    id: int
    user_id: int
    is_active: bool

    class Config:
        from_attributes = True

# Receipt Schemas
class ReceiptOut(BaseModel):
    id: int
    expense_id: int
    file_name: str
    extracted_amount: Optional[float]
    extracted_date: Optional[date]
    extracted_vendor: Optional[str]

    class Config:
        from_attributes = True

# Analytics Schemas
class CategoryAnalytics(BaseModel):
    category: str
    total: float
    count: int
    percentage: float

class MonthlyAnalytics(BaseModel):
    month: str
    total: float
    categories: list[CategoryAnalytics]

class SpendingTrend(BaseModel):
    date: date
    amount: float

class AnalyticsResponse(BaseModel):
    total_spent: float
    average_daily: float
    category_breakdown: list[CategoryAnalytics]
    trends: list[SpendingTrend]
    budget_status: Optional[dict] = None
