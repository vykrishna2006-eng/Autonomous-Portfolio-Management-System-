#!/usr/bin/env pwsh
# Yubi Wealth - Stop All Services (Windows PowerShell)

Write-Host "🛑 Stopping Yubi Wealth Platform..." -ForegroundColor Yellow
Write-Host ""

# Stop backend (uvicorn)
Write-Host "Stopping Backend (port 8000)..." -ForegroundColor Cyan
$backendProcess = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
if ($backendProcess) {
    foreach ($pid in $backendProcess) {
        try {
            Stop-Process -Id $pid -Force
            Write-Host "✅ Stopped backend process (PID: $pid)" -ForegroundColor Green
        } catch {
            Write-Host "⚠️  Could not stop process $pid" -ForegroundColor Yellow
        }
    }
} else {
    Write-Host "✅ No backend process running on port 8000" -ForegroundColor Green
}

# Stop frontend (vite)
Write-Host "Stopping Frontend (port 3000)..." -ForegroundColor Cyan
$frontendProcess = Get-NetTCPConnection -LocalPort 3000 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
if ($frontendProcess) {
    foreach ($pid in $frontendProcess) {
        try {
            Stop-Process -Id $pid -Force
            Write-Host "✅ Stopped frontend process (PID: $pid)" -ForegroundColor Green
        } catch {
            Write-Host "⚠️  Could not stop process $pid" -ForegroundColor Yellow
        }
    }
} else {
    Write-Host "✅ No frontend process running on port 3000" -ForegroundColor Green
}

Write-Host ""
Write-Host "✅ All services stopped!" -ForegroundColor Green
Write-Host ""
Write-Host "Press any key to exit..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
