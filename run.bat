@echo off
echo ============================================================
echo           🚀 Launching AI Agent Workspace 🚀
echo ============================================================
echo.

:: Start the FastAPI backend in a new window
echo [1/2] Starting FastAPI Backend on http://localhost:8000...
start "AI Backend (FastAPI)" cmd /k "title AI Backend && .venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000 --reload"

:: Start the Next.js frontend in a new window
echo [2/2] Starting Next.js Frontend on http://localhost:3000...
start "AI Frontend (Next.js)" cmd /k "title AI Frontend && cd frontend && npm run dev"

echo.
echo ============================================================
echo  Success! Both services are starting in separate windows.
echo  - Frontend Web UI: http://localhost:3000
echo  - Backend API:     http://localhost:8000
echo ============================================================
echo.
pause
