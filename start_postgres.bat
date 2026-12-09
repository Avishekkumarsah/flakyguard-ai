@echo off
title FlakyGuard AI - PostgreSQL 16
cd /d "%~dp0"
echo Starting PostgreSQL 16 on port 5433...
if exist "pgdata\postmaster.pid" (
    echo Cleaning up stale lock file...
    del /f /q "pgdata\postmaster.pid" >nul 2>&1
)
"C:\Program Files\PostgreSQL\16\bin\postgres.exe" -D "%~dp0pgdata" -p 5433 -h 127.0.0.1
pause
