from fastapi import APIRouter, Depends, HTTPException, File, UploadFile
from sqlalchemy.orm import Session
from datetime import date, datetime
import os
import re
from pathlib import Path
from ..db import crud, session
from ..db.models import Expense
from ..db.extended_models import Receipt
from ..schemas.extended import ReceiptOut
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from ..core.config import settings

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")

# Create uploads directory
UPLOAD_DIR = Path("uploads/receipts")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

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

def extract_receipt_data(text: str) -> dict:
    """
    Extract amount, date, and vendor from receipt text
    This is a simple regex-based extraction. For production, use proper OCR libraries.
    """
    result = {
        "amount": None,
        "date": None,
        "vendor": None
    }
    
    # Extract amount (looking for ₹ or Rs followed by numbers)
    amount_pattern = r'[₹Rs\.]\s*(\d+(?:,\d+)*(?:\.\d{2})?)'
    amount_matches = re.findall(amount_pattern, text)
    if amount_matches:
        # Get the largest amount (usually the total)
        amounts = [float(a.replace(',', '')) for a in amount_matches]
        result["amount"] = max(amounts)
    
    # Extract date (various formats)
    date_patterns = [
        r'(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})',
        r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})'
    ]
    for pattern in date_patterns:
        date_match = re.search(pattern, text)
        if date_match:
            try:
                date_str = date_match.group(1)
                # Try to parse the date
                for fmt in ['%d-%m-%Y', '%d/%m/%Y', '%Y-%m-%d', '%d-%m-%y']:
                    try:
                        result["date"] = datetime.strptime(date_str, fmt).date()
                        break
                    except:
                        continue
                if result["date"]:
                    break
            except:
                pass
    
    # Extract vendor (first line of text, usually)
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    if lines:
        result["vendor"] = lines[0][:100]  # Limit to 100 chars
    
    return result

@router.post("/receipts/upload")
async def upload_receipt(
    expense_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    """
    Upload a receipt image for an expense
    For production: Install pytesseract and PIL for real OCR
    pip install pytesseract pillow
    """
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Verify expense belongs to user
    expense = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.owner_id == user.id
    ).first()
    
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    # Validate file type
    allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp']
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Invalid file type. Only images allowed.")
    
    # Save file
    file_ext = file.filename.split('.')[-1]
    file_name = f"{user.id}_{expense_id}_{datetime.now().timestamp()}.{file_ext}"
    file_path = UPLOAD_DIR / file_name
    
    with open(file_path, 'wb') as f:
        content = await file.read()
        f.write(content)
    
    # Simple OCR simulation (for demo purposes)
    # In production, use:
    # from PIL import Image
    # import pytesseract
    # image = Image.open(file_path)
    # text = pytesseract.image_to_string(image)
    # extracted_data = extract_receipt_data(text)
    
    # For now, just save the receipt without OCR
    db_receipt = Receipt(
        expense_id=expense_id,
        file_path=str(file_path),
        file_name=file.filename,
        mime_type=file.content_type,
        extracted_amount=None,  # Would be from OCR
        extracted_date=None,    # Would be from OCR
        extracted_vendor=None   # Would be from OCR
    )
    db.add(db_receipt)
    db.commit()
    db.refresh(db_receipt)
    
    return {
        "message": "Receipt uploaded successfully",
        "receipt_id": db_receipt.id,
        "note": "OCR feature requires pytesseract installation for automatic data extraction"
    }

@router.get("/receipts/{expense_id}", response_model=list[ReceiptOut])
async def get_receipts(
    expense_id: int,
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    """Get all receipts for an expense"""
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Verify expense belongs to user
    expense = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.owner_id == user.id
    ).first()
    
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    
    receipts = db.query(Receipt).filter(Receipt.expense_id == expense_id).all()
    return receipts

@router.delete("/receipts/{receipt_id}")
async def delete_receipt(
    receipt_id: int,
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    """Delete a receipt"""
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    receipt = db.query(Receipt).join(Expense).filter(
        Receipt.id == receipt_id,
        Expense.owner_id == user.id
    ).first()
    
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")
    
    # Delete file
    try:
        os.remove(receipt.file_path)
    except:
        pass
    
    db.delete(receipt)
    db.commit()
    return {"detail": "Receipt deleted"}
