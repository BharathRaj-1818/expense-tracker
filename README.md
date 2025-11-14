# 💰 Expense Tracker

A full-stack expense tracking application with secure authentication, CRUD operations, and analytics. Built with FastAPI (Python), PostgreSQL, and vanilla JavaScript.

## 🚀 Features

- **User Authentication**: Secure JWT-based registration and login
- **Expense Management**: Full CRUD operations (Create, Read, Update, Delete)
- **Database**: PostgreSQL with ANSI SQL compliance
- **Analytics**: Track spending by category and date
- **Responsive UI**: Clean, modern frontend with real-time updates
- **Docker Support**: Easy deployment with Docker Compose
- **Testing**: Comprehensive pytest test suite
- **Cloud Ready**: Deployment instructions for Render, Railway, and AWS

## 📋 Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Docker & Docker Compose (optional, for containerized deployment)
- Node.js (optional, for frontend development)

## 🛠️ Installation & Setup

### Option 1: Docker Compose (Recommended)

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd expenses-tracker
   ```

2. **Create environment file**
   ```bash
   cp .env.example backend/.env
   ```

3. **Update `backend/.env` with your settings**
   ```
   SECRET_KEY=your-random-secret-key-here
   DATABASE_URL=postgresql+psycopg2://postgres:postgres@db:5432/expense_db
   ACCESS_TOKEN_EXPIRE_MINUTES=1440
   ```

4. **Start the application**
   ```bash
   docker-compose up --build
   ```

5. **Access the application**
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - Frontend: Open `frontend/index.html` in your browser

### Option 2: Local Development

1. **Set up PostgreSQL**
   ```bash
   # Create database
   psql -U postgres
   CREATE DATABASE expense_db;
   \q
   ```

2. **Install Python dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

3. **Create and configure `.env` file**
   ```bash
   cp ../.env.example .env
   # Edit .env with your database credentials
   ```

4. **Run the backend**
   ```bash
   uvicorn app.main:app --reload
   ```

5. **Open the frontend**
   - Simply open `frontend/index.html` in your browser
   - Or use a local server: `python -m http.server 3000` from the frontend directory

## 🧪 Running Tests

```bash
cd backend
pytest app/tests/ -v
```

For coverage report:
```bash
pytest app/tests/ --cov=app --cov-report=html
```

## 📁 Project Structure

```
expenses-tracker/
├── backend/
│   ├── app/
│   │   ├── api/              # API endpoints
│   │   │   ├── auth.py       # Authentication routes
│   │   │   └── expenses.py   # Expense CRUD routes
│   │   ├── core/             # Core configurations
│   │   │   ├── config.py     # Settings management
│   │   │   └── security.py   # JWT & password hashing
│   │   ├── db/               # Database layer
│   │   │   ├── base.py       # SQLAlchemy base
│   │   │   ├── models.py     # Database models
│   │   │   ├── crud.py       # Database operations
│   │   │   └── session.py    # DB session management
│   │   ├── schemas/          # Pydantic models
│   │   │   ├── user.py       # User schemas
│   │   │   └── expense.py    # Expense schemas
│   │   ├── tests/            # Test suite
│   │   │   ├── test_auth.py
│   │   │   └── test_expenses.py
│   │   └── main.py           # FastAPI application
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── index.html            # Main HTML
│   ├── app.js                # Frontend logic
│   └── style.css             # Styling
├── docker-compose.yml
├── init.sql                  # Database schema
├── .env.example              # Environment template
└── README.md
```

## 🔑 API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/token` - Login and get JWT token

### Expenses
- `POST /api/expenses/` - Create a new expense
- `GET /api/expenses/` - List all expenses for the logged-in user
- `GET /api/expenses/{id}` - Get a specific expense
- `PUT /api/expenses/{id}` - Update an expense
- `DELETE /api/expenses/{id}` - Delete an expense

### Interactive API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🚢 Deployment

### Deploy to Render

1. **Create a GitHub repository** with your code

2. **Sign up at [Render](https://render.com)**

3. **Create a PostgreSQL database**
   - Click "New +" → "PostgreSQL"
   - Note the internal database URL

4. **Create a Web Service**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Configure:
     - **Root Directory**: `backend`
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Add environment variables:
     - `DATABASE_URL`: (from Render PostgreSQL)
     - `SECRET_KEY`: (generate a random string)

5. **Deploy!**

### Deploy to Railway

1. **Create account at [Railway](https://railway.app)**

2. **New Project** → **Deploy from GitHub**

3. **Add PostgreSQL plugin**

4. **Configure environment variables**:
   - `DATABASE_URL`: (auto-configured)
   - `SECRET_KEY`: (add your secret)

5. **Deploy**

### Deploy to AWS EC2

1. **Launch EC2 Ubuntu instance**

2. **SSH into instance and install dependencies**:
   ```bash
   sudo apt update
   sudo apt install python3-pip python3-venv postgresql nginx
   ```

3. **Clone repository and set up**:
   ```bash
   git clone <your-repo>
   cd expenses-tracker/backend
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

4. **Configure PostgreSQL** (or use RDS)

5. **Set up systemd service** for Gunicorn/Uvicorn

6. **Configure Nginx as reverse proxy**

7. **Set up SSL with Let's Encrypt**

## 🔒 Security Notes

- Always use strong, random `SECRET_KEY` in production
- Use environment variables for sensitive data
- Enable HTTPS in production
- Regularly update dependencies
- Use proper CORS settings (update `allow_origins` in `main.py`)

## 🎨 Frontend Customization

The frontend uses vanilla JavaScript for simplicity. You can easily replace it with:
- React
- Vue.js
- Angular
- Any other framework

Just point the API calls to your backend URL.

## 📝 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | JWT signing key | Required |
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration time | 1440 (24h) |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'Add amazing feature'`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## 📄 License

This project is open source and available under the MIT License.

## 💡 Tips

- Use the `/docs` endpoint to test API calls interactively
- Check logs with `docker-compose logs -f` when using Docker
- Run tests before deploying: `pytest`
- Use Alembic for database migrations in production

## 🐛 Troubleshooting

**Database connection error?**
- Check your `DATABASE_URL` in `.env`
- Ensure PostgreSQL is running
- Verify database credentials

**CORS errors?**
- Update `allow_origins` in `backend/app/main.py`
- Use the correct frontend URL

**JWT token errors?**
- Verify `SECRET_KEY` is set
- Check token hasn't expired
- Ensure consistent `SECRET_KEY` across restarts

## 📧 Support

For issues and questions, please open an issue in the GitHub repository.

---

Built with ❤️ using FastAPI, PostgreSQL, and modern web technologies.
