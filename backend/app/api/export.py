from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional
import csv
from io import StringIO, BytesIO
from ..db import crud, session
from ..db.models import Expense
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

@router.get("/export/csv")
async def export_csv(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    """Export expenses as CSV file"""
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Query expenses
    query = db.query(Expense).filter(Expense.owner_id == user.id)
    if start_date:
        query = query.filter(Expense.date >= start_date)
    if end_date:
        query = query.filter(Expense.date <= end_date)
    
    expenses = query.order_by(Expense.date.desc()).all()
    
    # Create CSV
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date', 'Category', 'Amount (₹)', 'Description'])
    
    for exp in expenses:
        writer.writerow([
            exp.date.strftime('%Y-%m-%d'),
            exp.category or 'Uncategorized',
            f'{exp.amount:.2f}',
            exp.description or ''
        ])
    
    # Add summary
    writer.writerow([])
    writer.writerow(['Total', '', f'{sum(e.amount for e in expenses):.2f}', ''])
    writer.writerow(['Count', len(expenses), '', ''])
    
    output.seek(0)
    
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=expenses_{date.today()}.csv"
        }
    )

@router.get("/export/pdf")
async def export_pdf(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    """Export expenses as PDF report"""
    email = get_current_user_email(token)
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Query expenses
    query = db.query(Expense).filter(Expense.owner_id == user.id)
    if start_date:
        query = query.filter(Expense.date >= start_date)
    if end_date:
        query = query.filter(Expense.date <= end_date)
    
    expenses = query.order_by(Expense.date.desc()).all()
    
    # Generate simple HTML report (can be enhanced with reportlab for real PDF)
    html_content = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; }}
            h1 {{ color: #667eea; }}
            table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
            th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
            th {{ background-color: #667eea; color: white; }}
            .total {{ font-weight: bold; background-color: #f0f0f0; }}
        </style>
    </head>
    <body>
        <h1>Expense Report</h1>
        <p><strong>Period:</strong> {start_date or 'All time'} to {end_date or date.today()}</p>
        <p><strong>Generated:</strong> {date.today()}</p>
        
        <table>
            <thead>
                <tr>
                    <th>Date</th>
                    <th>Category</th>
                    <th>Amount (₹)</th>
                    <th>Description</th>
                </tr>
            </thead>
            <tbody>
    """
    
    total = 0
    for exp in expenses:
        html_content += f"""
                <tr>
                    <td>{exp.date}</td>
                    <td>{exp.category or 'Uncategorized'}</td>
                    <td>₹{exp.amount:.2f}</td>
                    <td>{exp.description or ''}</td>
                </tr>
        """
        total += exp.amount
    
    html_content += f"""
            </tbody>
            <tfoot>
                <tr class="total">
                    <td colspan="2"><strong>Total</strong></td>
                    <td><strong>₹{total:.2f}</strong></td>
                    <td><strong>{len(expenses)} expenses</strong></td>
                </tr>
            </tfoot>
        </table>
    </body>
    </html>
    """
    
    return StreamingResponse(
        iter([html_content]),
        media_type="text/html",
        headers={
            "Content-Disposition": f"attachment; filename=expense_report_{date.today()}.html"
        }
    )

@router.post("/import/csv")
async def import_csv(
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    """Import expenses from CSV file"""
    # This would require file upload handling
    # Placeholder for future implementation
    return {"message": "CSV import endpoint - to be implemented with file upload"}
