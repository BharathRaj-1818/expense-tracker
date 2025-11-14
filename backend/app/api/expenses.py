from fastapi import APIRouter, Depends, HTTPException
from typing import List
from sqlalchemy.orm import Session
from ..db import crud, session
from ..schemas import expense as expense_schema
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

@router.post("/", response_model=expense_schema.ExpenseOut)
def create(expense: expense_schema.ExpenseCreate, db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return crud.create_expense(db, owner_id=user.id, expense=expense)

@router.get("/", response_model=List[expense_schema.ExpenseOut])
def list_all(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return crud.list_expenses(db, owner_id=user.id, skip=skip, limit=limit)

@router.get("/{expense_id}", response_model=expense_schema.ExpenseOut)
def get_one(expense_id: int, db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    expense = crud.get_expense(db, user.id, expense_id)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense

@router.put("/{expense_id}", response_model=expense_schema.ExpenseOut)
def update(expense_id: int, expense_update: expense_schema.ExpenseCreate, db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    existing = crud.get_expense(db, user.id, expense_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Expense not found")
    return crud.update_expense(db, expense_id, expense_update)

@router.delete("/{expense_id}")
def delete(expense_id: int, db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    exp = crud.get_expense(db, user.id, expense_id)
    if not exp:
        raise HTTPException(status_code=404, detail="Expense not found")
    crud.delete_expense(db, expense_id)
    return {"detail": "Deleted"}
