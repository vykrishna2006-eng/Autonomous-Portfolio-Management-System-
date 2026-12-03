#!/usr/bin/env pwsh
# Yubi Wealth - Start All Services (Windows PowerShell)
# This script starts both backend and frontend services

Write-Host "🚀 Starting Yubi Wealth Platform..." -ForegroundColor Cyan
Write-Host ""

# Check if .env exists
if (-not (Test-Path ".env")) {
    Write-Host "⚠️  .env file not found!" -ForegroundColor Yellow
    Write-Host "Creating .env from .env.example..." -ForegroundColor Yellow
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
        Write-Host "✅ .env file created. Please edit it with your MongoDB URI." -ForegroundColor Green
        Write-Host ""
    } else {
        Write-Host "❌ .env.example not found!" -ForegroundColor Red
        exit 1
    }
}

# Check if virtual environment exists
if (-not (Test-Path "venv\Scripts\Activate.ps1")) {
    Write-Host "⚠️  Virtual environment not found!" -ForegroundColor Yellow
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "✅ Virtual environment created." -ForegroundColor Green
}

# Activate virtual environment and install dependencies
Write-Host "📦 Checking Python dependencies..." -ForegroundColor Cyan
& "venv\Scripts\Activate.ps1"
pip install -q -r requirements.txt
Write-Host "✅ Python dependencies ready." -ForegroundColor Green
Write-Host ""

# Check if frontend dependencies are installed
Write-Host "📦 Checking frontend dependencies..." -ForegroundColor Cyan
Set-Location frontend
if (-not (Test-Path "node_modules")) {
    Write-Host "Installing frontend dependencies..." -ForegroundColor Yellow
    npm install --silent
}
Write-Host "✅ Frontend dependencies ready." -ForegroundColor Green
Set-Location ..
Write-Host ""

# Start backend in a new window
Write-Host "🔧 Starting Backend (FastAPI)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; .\venv\Scripts\Activate.ps1; Write-Host '🔧 Backend starting on http://localhost:8000' -ForegroundColor Green; uvicorn src.main:app --reload --host 0.0.0.0 --port 8000"
Start-Sleep -Seconds 3

# Start frontend in a new window
Write-Host "🎨 Starting Frontend (React)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\frontend'; Write-Host '🎨 Frontend starting on http://localhost:3000' -ForegroundColor Green; npm run dev"
Start-Sleep -Seconds 3

Write-Host ""
Write-Host "✅ Yubi Wealth Platform is starting!" -ForegroundColor Green
Write-Host ""
Write-Host "📊 Services:" -ForegroundColor Cyan
Write-Host "   Backend:  http://localhost:8000" -ForegroundColor White
Write-Host "   Frontend: http://localhost:3000" -ForegroundColor White
Write-Host "   API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "⏳ Please wait 10-15 seconds for services to fully start..." -ForegroundColor Yellow
Write-Host ""
Write-Host "🌐 Opening browser..." -ForegroundColor Cyan
Start-Sleep -Seconds 10
Start-Process "http://localhost:3000"

Write-Host ""
Write-Host "✨ All services started successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Press any key to exit this window..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
