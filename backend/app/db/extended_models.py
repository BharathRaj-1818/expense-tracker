from sqlalchemy import Column, Integer, String, Float, ForeignKey, Boolean, Date as SQLDate, DateTime
from sqlalchemy.orm import relationship
from .base import Base
from datetime import datetime

class Budget(Base):
    __tablename__ = "budgets"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    category = Column(String, nullable=True)  # None for overall budget
    amount = Column(Float, nullable=False)
    period = Column(String, default="monthly")  # 'monthly', 'weekly', 'yearly'
    start_date = Column(SQLDate, nullable=False)
    end_date = Column(SQLDate, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class RecurringExpense(Base):
    __tablename__ = "recurring_expenses"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    amount = Column(Float, nullable=False)
    category = Column(String, index=True)
    description = Column(String, nullable=True)
    frequency = Column(String, nullable=False)  # 'daily', 'weekly', 'monthly', 'yearly'
    next_due_date = Column(SQLDate, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Receipt(Base):
    __tablename__ = "receipts"
    id = Column(Integer, primary_key=True, index=True)
    expense_id = Column(Integer, ForeignKey("expenses.id"))
    file_path = Column(String, nullable=False)
    file_name = Column(String, nullable=False)
    mime_type = Column(String)
    extracted_amount = Column(Float, nullable=True)
    extracted_date = Column(SQLDate, nullable=True)
    extracted_vendor = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
