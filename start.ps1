# PowerShell one-command execution script for Yubi Wealth Platform

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Yubi Wealth Platform - Quick Start" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is installed
try {
    docker --version | Out-Null
    Write-Host "✓ Docker found" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker is not installed. Please install Docker Desktop first." -ForegroundColor Red
    exit 1
}

# Check if .env exists
if (-Not (Test-Path .env)) {
    Write-Host "Creating .env from .env.example..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "⚠ Please update .env with your MongoDB Atlas URI if needed" -ForegroundColor Yellow
    Write-Host ""
}

Write-Host "Starting Yubi Wealth Platform..." -ForegroundColor Cyan
Write-Host ""

# Build and start containers
docker-compose up --build -d

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Platform Status" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "✓ Backend API: http://localhost:8000" -ForegroundColor Green
Write-Host "✓ API Docs: http://localhost:8000/docs" -ForegroundColor Green
Write-Host "✓ Frontend: http://localhost:3000" -ForegroundColor Green
Write-Host "✓ MongoDB: localhost:27017" -ForegroundColor Green
Write-Host ""
Write-Host "To view logs: docker-compose logs -f" -ForegroundColor Yellow
Write-Host "To stop: docker-compose down" -ForegroundColor Yellow
Write-Host "======================================" -ForegroundColor Cyan
