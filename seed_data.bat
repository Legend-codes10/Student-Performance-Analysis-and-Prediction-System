@echo off
echo ============================================
echo   Student Performance - Seed Demo Data
echo ============================================

cd /d "%~dp0backend"
call venv\Scripts\activate.bat
python seed.py
pause
