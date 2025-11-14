from sqlalchemy.orm import Session
from . import models
from ..schemas import user as user_schema, expense as expense_schema
from ..core.security import get_password_hash, verify_password

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: user_schema.UserCreate):
    hashed = get_password_hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user

def create_expense(db: Session, owner_id: int, expense: expense_schema.ExpenseCreate):
    db_expense = models.Expense(owner_id=owner_id, amount=expense.amount,
                                category=expense.category, description=expense.description,
                                date=expense.date)
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense

def list_expenses(db: Session, owner_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Expense).filter(models.Expense.owner_id == owner_id).offset(skip).limit(limit).all()

def get_expense(db: Session, owner_id: int, expense_id: int):
    return db.query(models.Expense).filter(models.Expense.owner_id == owner_id, models.Expense.id == expense_id).first()

def update_expense(db: Session, expense_id: int, expense_update: expense_schema.ExpenseCreate):
    db_expense = db.query(models.Expense).get(expense_id)
    if db_expense:
        db_expense.amount = expense_update.amount
        db_expense.category = expense_update.category
        db_expense.description = expense_update.description
        db_expense.date = expense_update.date
        db.commit()
        db.refresh(db_expense)
    return db_expense

def delete_expense(db: Session, expense_id: int):
    exp = db.query(models.Expense).get(expense_id)
    if exp:
        db.delete(exp)
        db.commit()
    return exp
