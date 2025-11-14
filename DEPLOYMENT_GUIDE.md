# Expense Tracker - Render Deployment Guide

## 🚀 Deploy to Render

Follow these steps to deploy your expense tracker to Render:

### Step 1: Push to GitHub

```bash
cd c:\Users\PALADI` BHARATHRAJ\Desktop\Projects-317\expenses-tracker

# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit - Ready for Render deployment"

# Create repository on GitHub and push
git remote add origin https://github.com/YOUR_USERNAME/expense-tracker.git
git branch -M main
git push -u origin main
```

### Step 2: Deploy Backend on Render

1. **Go to [Render Dashboard](https://dashboard.render.com/)**

2. **Create New Web Service**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Select the repository

3. **Configure Backend Service:**
   - **Name:** `expense-tracker-api`
   - **Region:** Choose closest to you
   - **Branch:** `main`
   - **Root Directory:** `backend`
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

4. **Add Environment Variables:**
   - Click "Advanced" → "Add Environment Variable"
   - `SECRET_KEY` = `your-secret-key-here-random-string`
   - `DATABASE_URL` = (Will add after creating database)

5. **Click "Create Web Service"** (Don't deploy yet - wait for database)

### Step 3: Create PostgreSQL Database

1. **In Render Dashboard**
   - Click "New +" → "PostgreSQL"
   - **Name:** `expense-tracker-db`
   - **Database:** `expense_tracker`
   - **User:** `expense_user`
   - **Region:** Same as your web service
   - **Plan:** Free

2. **Click "Create Database"**

3. **Copy Internal Database URL**
   - After creation, go to database page
   - Copy the "Internal Database URL"

4. **Update Backend Environment Variable**
   - Go back to your web service
   - Settings → Environment
   - Update `DATABASE_URL` with the Internal Database URL
   - Click "Save Changes"

### Step 4: Deploy Frontend

You have two options:

#### Option A: Deploy to Vercel (Recommended for frontend)

1. **Go to [Vercel](https://vercel.com)**
2. **Import Git Repository**
3. **Configure:**
   - **Root Directory:** `frontend`
   - Click "Deploy"

4. **Update API URL:**
   - After backend deploys, copy your backend URL (e.g., `https://expense-tracker-api.onrender.com`)
   - In Vercel, go to Settings → Environment Variables
   - Add: `VITE_API_URL` = `https://your-backend-url.onrender.com/api`
   - Or manually update `frontend/app.js` line 1 to use your backend URL
   - Redeploy

#### Option B: Deploy to Render (Static Site)

1. **Create New Static Site**
   - Click "New +" → "Static Site"
   - Connect same GitHub repository
   - **Root Directory:** `frontend`
   - **Build Command:** Leave empty
   - **Publish Directory:** `.`

2. **Update app.js:**
   - Before deploying, update `frontend/app.js`
   - Change `const API = "http://localhost:8000/api";`
   - To: `const API = "https://your-backend-url.onrender.com/api";`
   - Commit and push changes

### Step 5: Update CORS Settings

After deployment, update backend CORS to allow your frontend domain:

1. **Edit `backend/app/main.py`:**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://your-frontend-url.vercel.app",
        "https://your-frontend-url.onrender.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

2. **Commit and push** - Render will auto-deploy

### Step 6: Test Your Application

1. Visit your frontend URL
2. Register a new account
3. Test all features:
   - ✅ Add expenses
   - ✅ View analytics
   - ✅ Set budgets
   - ✅ Create recurring expenses
   - ✅ Export reports

## 🔗 Your Live URLs

After deployment, you'll have:
- **Frontend:** `https://expense-tracker-frontend.vercel.app` (or `.onrender.com`)
- **Backend API:** `https://expense-tracker-api.onrender.com`
- **API Docs:** `https://expense-tracker-api.onrender.com/docs`

## 📝 Important Notes

### Free Tier Limitations:
- **Render Free:** Services spin down after 15 min of inactivity (first request takes ~30 sec)
- **PostgreSQL Free:** 90 days expiration (can create new one)
- **Vercel Free:** Unlimited bandwidth

### Performance Tips:
- Backend may be slow on first request (cold start)
- Consider upgrading to paid tier for production use
- Use environment variables for sensitive data

### Database Migrations:
If you need to run migrations:
```bash
# In Render web service Shell
cd backend
alembic upgrade head
```

## 🐛 Troubleshooting

**Backend won't start?**
- Check logs in Render dashboard
- Verify environment variables are set
- Check DATABASE_URL format

**Frontend can't connect?**
- Verify API URL in `app.js` is correct
- Check CORS settings in backend
- Open browser console for errors

**Database connection errors?**
- Use Internal Database URL (not External)
- Verify DATABASE_URL in environment variables
- Check database is in same region

## ✅ Checklist

Before deploying:
- [ ] Code pushed to GitHub
- [ ] requirements.txt updated with bcrypt (not passlib)
- [ ] Environment variables configured
- [ ] CORS origins updated
- [ ] Frontend API URL updated
- [ ] Database created and connected

## 🎉 You're Done!

Share your live link with anyone:
`https://your-app-name.vercel.app`

Enjoy your deployed expense tracker! 🚀
