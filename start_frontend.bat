@echo off
echo ============================================
echo   Student Performance - Frontend Setup
echo ============================================

cd /d "%~dp0frontend"

echo.
echo [1/2] Installing Node packages...
call npm install

echo.
echo [2/2] Starting Vite dev server on http://localhost:5173
echo.
call npm run dev
