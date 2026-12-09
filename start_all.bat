@echo off
title FlakyGuard AI - Stack Launcher
cd /d "%~dp0"

echo ===================================================
echo   Starting FlakyGuard AI Full-Stack Platform
echo ===================================================

:: 1. Clean stale PostgreSQL pid if any
if exist "pgdata\postmaster.pid" (
    echo Cleaning up stale database lock...
    del /f /q "pgdata\postmaster.pid" >nul 2>&1
)

:: 2. Start PostgreSQL 16 on port 5433 in a separate window
echo Starting PostgreSQL 16 on port 5433...
start "FlakyGuard - PostgreSQL (Port 5433)" "C:\Program Files\PostgreSQL\16\bin\postgres.exe" -D "%~dp0pgdata" -p 5433 -h 127.0.0.1

:: Wait 3 seconds for PostgreSQL to initialize
timeout /t 3 /nobreak >nul

:: 3. Start Backend API on port 8001 in a separate window
echo Starting Backend API on port 8001...
start "FlakyGuard - Backend API (Port 8001)" cmd /k "cd /d %~dp0backend && python run.py"

:: 4. Start Frontend on port 5173 in a separate window
echo Starting Frontend on port 5173...
start "FlakyGuard - Frontend Dashboard (Port 5173)" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ===================================================
echo   All 3 services are launching:
echo   - PostgreSQL:  127.0.0.1:5433
echo   - Backend API: http://127.0.0.1:8001 (Docs: /api/docs)
echo   - Frontend UI: http://localhost:5173
echo ===================================================
echo.
pause
