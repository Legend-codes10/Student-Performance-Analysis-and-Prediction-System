@echo off
echo ============================================
echo   Student Performance - Streamlit Frontend
echo ============================================

cd /d "%~dp0streamlit_app"

echo.
echo [1/2] Installing Streamlit dependencies...
call ..\backend\venv\Scripts\activate.bat
pip install -r requirements.txt --quiet --upgrade

echo.
echo [2/2] Starting Streamlit on http://localhost:8501
echo       Make sure FastAPI is running on port 8000 first!
echo.
streamlit run app.py --server.port 8501
