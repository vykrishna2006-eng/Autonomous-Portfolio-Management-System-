# Yubi Wealth - Local Setup Script (No Docker)

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Yubi Wealth - Local Setup" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
try {
    $pythonVersion = python --version
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.11+" -ForegroundColor Red
    exit 1
}

# Check Node
try {
    $nodeVersion = node --version
    Write-Host "✓ Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Node.js not found. Please install Node.js 18+" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Setting up backend..." -ForegroundColor Cyan

# Create virtual environment
if (-Not (Test-Path venv)) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate virtual environment
.\venv\Scripts\Activate.ps1
Write-Host "✓ Virtual environment activated" -ForegroundColor Green

# Install backend dependencies
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt
Write-Host "✓ Backend dependencies installed" -ForegroundColor Green

# Create .env if doesn't exist
if (-Not (Test-Path .env)) {
    Write-Host "Creating .env file..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "⚠ Please update .env with your MongoDB Atlas URI" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Setting up frontend..." -ForegroundColor Cyan
cd frontend

# Install frontend dependencies
Write-Host "Installing npm dependencies..." -ForegroundColor Yellow
npm install
Write-Host "✓ Frontend dependencies installed" -ForegroundColor Green

cd ..

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Update .env with your MongoDB Atlas URI" -ForegroundColor White
Write-Host "2. Run backend: uvicorn src.main:app --reload" -ForegroundColor White
Write-Host "3. Run frontend: cd frontend && npm start" -ForegroundColor White
Write-Host "4. Run simulation: python run_simulation.py" -ForegroundColor White
Write-Host ""
