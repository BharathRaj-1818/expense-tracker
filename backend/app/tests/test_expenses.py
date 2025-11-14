import pytest
from httpx import AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.db.base import Base
from app.api.expenses import get_db
from datetime import date

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_expenses.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create test tables
Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

async def get_auth_token(ac: AsyncClient, email: str, password: str):
    """Helper function to register and login a user"""
    await ac.post(
        "/api/auth/register",
        json={"email": email, "password": password}
    )
    response = await ac.post(
        "/api/auth/token",
        data={"username": email, "password": password}
    )
    return response.json()["access_token"]

@pytest.mark.asyncio
async def test_create_expense():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        token = await get_auth_token(ac, "expense1@example.com", "password123")
        
        response = await ac.post(
            "/api/expenses/",
            json={
                "amount": 50.75,
                "category": "Food",
                "description": "Lunch at restaurant",
                "date": str(date.today())
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["amount"] == 50.75
        assert data["category"] == "Food"
        assert "id" in data

@pytest.mark.asyncio
async def test_list_expenses():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        token = await get_auth_token(ac, "expense2@example.com", "password123")
        
        # Create some expenses
        await ac.post(
            "/api/expenses/",
            json={
                "amount": 30.0,
                "category": "Transport",
                "date": str(date.today())
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        await ac.post(
            "/api/expenses/",
            json={
                "amount": 100.0,
                "category": "Shopping",
                "date": str(date.today())
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        
        # List expenses
        response = await ac.get(
            "/api/expenses/",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

@pytest.mark.asyncio
async def test_delete_expense():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        token = await get_auth_token(ac, "expense3@example.com", "password123")
        
        # Create expense
        create_response = await ac.post(
            "/api/expenses/",
            json={
                "amount": 25.0,
                "category": "Entertainment",
                "date": str(date.today())
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        expense_id = create_response.json()["id"]
        
        # Delete expense
        delete_response = await ac.delete(
            f"/api/expenses/{expense_id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert delete_response.status_code == 200
        
        # Verify it's deleted
        get_response = await ac.get(
            f"/api/expenses/{expense_id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert get_response.status_code == 404

@pytest.mark.asyncio
async def test_unauthorized_access():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # Try to access expenses without token
        response = await ac.get("/api/expenses/")
        assert response.status_code == 401

@pytest.mark.asyncio
async def test_update_expense():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        token = await get_auth_token(ac, "expense4@example.com", "password123")
        
        # Create expense
        create_response = await ac.post(
            "/api/expenses/",
            json={
                "amount": 40.0,
                "category": "Food",
                "date": str(date.today())
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        expense_id = create_response.json()["id"]
        
        # Update expense
        update_response = await ac.put(
            f"/api/expenses/{expense_id}",
            json={
                "amount": 45.0,
                "category": "Food & Drinks",
                "description": "Updated",
                "date": str(date.today())
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert update_response.status_code == 200
        data = update_response.json()
        assert data["amount"] == 45.0
        assert data["category"] == "Food & Drinks"
