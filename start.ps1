# Expense Tracker - Startup Script
Write-Host "🚀 Starting Expense Tracker..." -ForegroundColor Green

# Start Backend
Write-Host "`n📦 Starting Backend Server..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\backend'; python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"

# Wait a bit for backend to start
Start-Sleep -Seconds 3

# Start Frontend
Write-Host "🎨 Starting Frontend Server..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\frontend'; python -m http.server 3000"

# Wait a bit for frontend to start
Start-Sleep -Seconds 2

# Open browsers
Write-Host "`n🌐 Opening applications in browser..." -ForegroundColor Yellow
Start-Process "http://localhost:3000"
Start-Sleep -Seconds 1
Start-Process "http://127.0.0.1:8000/docs"

Write-Host "`n✅ Expense Tracker is running!" -ForegroundColor Green
Write-Host "   - Frontend: http://localhost:3000" -ForegroundColor White
Write-Host "   - Backend API: http://127.0.0.1:8000" -ForegroundColor White
Write-Host "   - API Docs: http://127.0.0.1:8000/docs" -ForegroundColor White
Write-Host "`n⚠️  To stop the servers, close the terminal windows." -ForegroundColor Yellow
