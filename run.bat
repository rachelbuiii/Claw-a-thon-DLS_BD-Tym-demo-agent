@echo off
echo ========================================
echo    BD Intelligence Agent
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [LOI] Python chua duoc cai dat. Vui long cai Python tai https://python.org
    pause
    exit /b 1
)

REM Install dependencies if needed
echo [1/2] Kiem tra va cai dat thu vien...
python -m pip install -r requirements.txt -q

echo [2/2] Khoi dong BD Intelligence Agent...
echo.
echo Mo trinh duyet tai: http://localhost:8501
echo Nhan Ctrl+C de dung
echo.
python -m streamlit run app.py --server.port 8501 --server.headless false

pause
