from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import date, datetime, timedelta
from typing import List, Optional
from ..db import crud, session
from ..db.models import Expense
from ..db.extended_models import Budget, RecurringExpense
from ..schemas.extended import (
    AnalyticsResponse, CategoryAnalytics, SpendingTrend,
    BudgetCreate, BudgetOut,
    RecurringExpenseCreate, RecurringExpenseOut
)
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from ..core.config import settings

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")

def get_db():
    db = session.SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user_email(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        email = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return email
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Analytics Endpoints
@router.get("/analytics", response_model=AnalyticsResponse)
async def get_analytics(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    """Get comprehensive analytics for expenses"""
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Default to last 30 days if no dates provided
    if not end_date:
        end_date = date.today()
    if not start_date:
        start_date = end_date - timedelta(days=30)
    
    # Get expenses in date range
    expenses = db.query(Expense).filter(
        Expense.owner_id == user.id,
        Expense.date >= start_date,
        Expense.date <= end_date
    ).all()
    
    # Calculate total spent
    total_spent = sum(e.amount for e in expenses)
    
    # Calculate average daily spending
    days = (end_date - start_date).days + 1
    average_daily = total_spent / days if days > 0 else 0
    
    # Category breakdown
    category_data = {}
    for expense in expenses:
        cat = expense.category or "Uncategorized"
        if cat not in category_data:
            category_data[cat] = {"total": 0, "count": 0}
        category_data[cat]["total"] += expense.amount
        category_data[cat]["count"] += 1
    
    category_breakdown = [
        CategoryAnalytics(
            category=cat,
            total=data["total"],
            count=data["count"],
            percentage=(data["total"] / total_spent * 100) if total_spent > 0 else 0
        )
        for cat, data in category_data.items()
    ]
    
    # Spending trends (daily aggregation)
    trend_data = {}
    for expense in expenses:
        if expense.date not in trend_data:
            trend_data[expense.date] = 0
        trend_data[expense.date] += expense.amount
    
    trends = [
        SpendingTrend(date=d, amount=amt)
        for d, amt in sorted(trend_data.items())
    ]
    
    # Budget status
    budget = db.query(Budget).filter(
        Budget.user_id == user.id,
        Budget.start_date <= end_date,
        Budget.end_date >= start_date,
        Budget.category == None  # Overall budget
    ).first()
    
    budget_status = None
    if budget:
        budget_status = {
            "budget_amount": budget.amount,
            "spent": total_spent,
            "remaining": budget.amount - total_spent,
            "percentage_used": (total_spent / budget.amount * 100) if budget.amount > 0 else 0
        }
    
    return AnalyticsResponse(
        total_spent=total_spent,
        average_daily=average_daily,
        category_breakdown=category_breakdown,
        trends=trends,
        budget_status=budget_status
    )

@router.get("/analytics/monthly/{year}/{month}")
async def get_monthly_analytics(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    """Get analytics for a specific month"""
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Calculate month boundaries
    from calendar import monthrange
    start_date = date(year, month, 1)
    _, last_day = monthrange(year, month)
    end_date = date(year, month, last_day)
    
    expenses = db.query(Expense).filter(
        Expense.owner_id == user.id,
        Expense.date >= start_date,
        Expense.date <= end_date
    ).all()
    
    total = sum(e.amount for e in expenses)
    
    # Category breakdown
    category_data = {}
    for expense in expenses:
        cat = expense.category or "Uncategorized"
        if cat not in category_data:
            category_data[cat] = {"total": 0, "count": 0}
        category_data[cat]["total"] += expense.amount
        category_data[cat]["count"] += 1
    
    categories = [
        {
            "category": cat,
            "total": data["total"],
            "count": data["count"],
            "percentage": (data["total"] / total * 100) if total > 0 else 0
        }
        for cat, data in category_data.items()
    ]
    
    return {
        "month": f"{year}-{month:02d}",
        "total": total,
        "count": len(expenses),
        "categories": categories
    }

# Budget Endpoints
@router.post("/budgets", response_model=BudgetOut)
async def create_budget(
    budget: BudgetCreate,
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    """Create a new budget"""
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db_budget = Budget(
        user_id=user.id,
        category=budget.category,
        amount=budget.amount,
        period=budget.period,
        start_date=budget.start_date,
        end_date=budget.end_date
    )
    db.add(db_budget)
    db.commit()
    db.refresh(db_budget)
    return db_budget

@router.get("/budgets", response_model=List[BudgetOut])
async def list_budgets(
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    """List all budgets for current user"""
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    budgets = db.query(Budget).filter(Budget.user_id == user.id).all()
    return budgets

@router.delete("/budgets/{budget_id}")
async def delete_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    """Delete a budget"""
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    budget = db.query(Budget).filter(
        Budget.id == budget_id,
        Budget.user_id == user.id
    ).first()
    
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    
    db.delete(budget)
    db.commit()
    return {"detail": "Budget deleted"}

# Recurring Expenses Endpoints
@router.post("/recurring", response_model=RecurringExpenseOut)
async def create_recurring_expense(
    recurring: RecurringExpenseCreate,
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    """Create a recurring expense"""
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db_recurring = RecurringExpense(
        user_id=user.id,
        amount=recurring.amount,
        category=recurring.category,
        description=recurring.description,
        frequency=recurring.frequency,
        next_due_date=recurring.next_due_date,
        is_active=True
    )
    db.add(db_recurring)
    db.commit()
    db.refresh(db_recurring)
    return db_recurring

@router.get("/recurring", response_model=List[RecurringExpenseOut])
async def list_recurring_expenses(
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    """List all recurring expenses for current user"""
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    recurring = db.query(RecurringExpense).filter(
        RecurringExpense.user_id == user.id
    ).all()
    return recurring

@router.delete("/recurring/{recurring_id}")
async def delete_recurring_expense(
    recurring_id: int,
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    """Delete a recurring expense"""
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    recurring = db.query(RecurringExpense).filter(
        RecurringExpense.id == recurring_id,
        RecurringExpense.user_id == user.id
    ).first()
    
    if not recurring:
        raise HTTPException(status_code=404, detail="Recurring expense not found")
    
    db.delete(recurring)
    db.commit()
    return {"detail": "Recurring expense deleted"}

@router.post("/recurring/{recurring_id}/toggle")
async def toggle_recurring_expense(
    recurring_id: int,
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    """Toggle active status of recurring expense"""
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    recurring = db.query(RecurringExpense).filter(
        RecurringExpense.id == recurring_id,
        RecurringExpense.user_id == user.id
    ).first()
    
    if not recurring:
        raise HTTPException(status_code=404, detail="Recurring expense not found")
    
    recurring.is_active = not recurring.is_active
    db.commit()
    db.refresh(recurring)
    return recurring
