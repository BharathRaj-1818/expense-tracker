# 🚀 Quick Start Guide

## Project Status: ✅ Running Successfully!

Your Expense Tracker application is now running with the following components:

### 🌐 Access Points
- **Frontend Application**: http://localhost:3000
- **Backend API**: http://127.0.0.1:8000
- **API Documentation**: http://127.0.0.1:8000/docs (Swagger UI)

### ✅ Fixed Issues
1. ✓ Installed missing dependencies (`pydantic-settings`, `email-validator`)
2. ✓ Updated Pydantic schemas from V1 to V2 syntax (`orm_mode` → `from_attributes`)
3. ✓ Configured SQLite database for local development (no PostgreSQL needed)
4. ✓ Added SQLite-specific connection arguments
5. ✓ Created environment configuration file

### 📋 Current Configuration
- **Database**: SQLite (local file: `backend/expense_tracker.db`)
- **Backend Port**: 8000
- **Frontend Port**: 3000
- **Authentication**: JWT with bcrypt password hashing

### 🎯 How to Use

#### First Time Setup (Already Done!)
```powershell
# All dependencies are installed
# Environment is configured
# Servers are running
```

#### Using the Application
1. **Open Frontend**: http://localhost:3000
2. **Register a new user**:
   - Enter email and password
   - Click "Register"
3. **Login**:
   - Enter your credentials
   - Click "Login"
4. **Add Expenses**:
   - Fill in amount, category, date, and description
   - Click "Add Expense"
5. **View & Manage**:
   - See all your expenses listed below
   - Delete expenses using the delete button
   - Total amount is calculated automatically

#### Testing the API
1. Open **Swagger UI**: http://127.0.0.1:8000/docs
2. Try the endpoints:
   - `/api/auth/register` - Register new user
   - `/api/auth/token` - Get JWT token
   - `/api/expenses/` - CRUD operations (requires authentication)

### 🔄 Starting the Application

#### Option 1: Use the Startup Script
```powershell
.\start.ps1
```

#### Option 2: Manual Start
```powershell
# Terminal 1 - Backend
cd backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Terminal 2 - Frontend
cd frontend
python -m http.server 3000
```

### 🛑 Stopping the Application
- Close the terminal windows running the servers
- Or press `Ctrl+C` in each terminal

### 📁 Project Structure
```
expenses-tracker/
├── backend/
│   ├── app/
│   │   ├── api/          # API endpoints
│   │   ├── core/         # Config & security
│   │   ├── db/           # Database models & CRUD
│   │   ├── schemas/      # Pydantic models
│   │   └── tests/        # Test suite
│   ├── .env              # Environment variables
│   └── expense_tracker.db # SQLite database (auto-created)
├── frontend/
│   ├── index.html        # Main page
│   ├── app.js           # Frontend logic
│   └── style.css        # Styling
└── start.ps1            # Startup script
```

### 🧪 Running Tests
```powershell
cd backend
pytest app/tests/ -v
```

### 📝 Database Migration to PostgreSQL (Production)
When you're ready to deploy with PostgreSQL:

1. Update `backend/.env`:
```
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/expense_db
```

2. Install PostgreSQL and create database:
```sql
CREATE DATABASE expense_db;
```

3. Run the app - tables will be created automatically

### 🚀 Deployment
See `README.md` for detailed deployment instructions to:
- Render (recommended)
- Railway
- AWS EC2

### 🎨 Features Implemented
- ✅ User Registration & JWT Authentication
- ✅ Secure Password Hashing (bcrypt)
- ✅ CRUD Operations for Expenses
- ✅ Category-based Organization
- ✅ Date Tracking
- ✅ Total Calculation
- ✅ Responsive UI
- ✅ Real-time Updates
- ✅ Error Handling
- ✅ CORS Enabled
- ✅ API Documentation

### 🔧 Troubleshooting

**Frontend not loading?**
- Ensure http://localhost:3000 is accessible
- Check if port 3000 is free

**Backend errors?**
- Check terminal output for errors
- Verify `.env` file exists in `backend/` folder
- Ensure all dependencies are installed

**Database issues?**
- Delete `backend/expense_tracker.db` and restart (tables will be recreated)
- Check file permissions

### 💡 Next Steps
1. Try creating an account and adding expenses
2. Explore the API documentation at http://127.0.0.1:8000/docs
3. Run the test suite to verify everything works
4. Customize the frontend styling in `frontend/style.css`
5. Add more features or deploy to the cloud!

---
**Status**: 🟢 All systems operational!
