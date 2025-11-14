import pytest
from httpx import AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.db.base import Base
from app.db.session import SessionLocal
from app.api.auth import get_db

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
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

@pytest.mark.asyncio
async def test_register_user():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post(
            "/api/auth/register",
            json={"email": "test@example.com", "password": "testpassword123"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert "id" in data

@pytest.mark.asyncio
async def test_register_duplicate_email():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # First registration
        await ac.post(
            "/api/auth/register",
            json={"email": "duplicate@example.com", "password": "password123"}
        )
        # Try to register again with same email
        response = await ac.post(
            "/api/auth/register",
            json={"email": "duplicate@example.com", "password": "password456"}
        )
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()

@pytest.mark.asyncio
async def test_login_success():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # Register user
        await ac.post(
            "/api/auth/register",
            json={"email": "login@example.com", "password": "password123"}
        )
        # Login
        response = await ac.post(
            "/api/auth/token",
            data={"username": "login@example.com", "password": "password123"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

@pytest.mark.asyncio
async def test_login_wrong_password():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # Register user
        await ac.post(
            "/api/auth/register",
            json={"email": "wrongpass@example.com", "password": "correctpassword"}
        )
        # Try login with wrong password
        response = await ac.post(
            "/api/auth/token",
            data={"username": "wrongpass@example.com", "password": "wrongpassword"}
        )
        assert response.status_code == 400

@pytest.mark.asyncio
async def test_login_nonexistent_user():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post(
            "/api/auth/token",
            data={"username": "nonexistent@example.com", "password": "password123"}
        )
        assert response.status_code == 400
