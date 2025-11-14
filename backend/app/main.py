from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import auth, expenses, advanced, export, receipts
from .db.base import Base
from .db.session import engine
from .core.config import settings

# Import models to ensure they're registered with Base
from .db import models, extended_models

app = FastAPI(title=settings.PROJECT_NAME)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables (for development - use Alembic migrations in production)
Base.metadata.create_all(bind=engine)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(expenses.router, prefix="/api/expenses", tags=["expenses"])
app.include_router(advanced.router, prefix="/api/advanced", tags=["advanced"])
app.include_router(export.router, prefix="/api", tags=["export"])
app.include_router(receipts.router, prefix="/api", tags=["receipts"])

@app.get("/")
def root():
    return {"message": "Expense Tracker API", "docs": "/docs"}
