@echo off
echo ============================================================
echo  AI Avatar Studio — Windows Quick Setup
echo ============================================================

REM 1. Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Install from https://python.org
    pause & exit /b 1
)

REM 2. Check Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js not found. Install from https://nodejs.org
    pause & exit /b 1
)

REM 3. Check Git
git --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Git not found. Install from https://git-scm.com
    pause & exit /b 1
)

REM 4. Backend Python deps
echo.
echo [1/4] Installing backend Python dependencies...
cd /d "%~dp0..\backend"
pip install -r requirements.txt

REM 5. Frontend deps
echo.
echo [2/4] Installing frontend Node dependencies...
cd /d "%~dp0..\frontend"
npm install

REM 6. Download models
echo.
echo [3/4] Downloading AI models (this may take 15-30 min on first run)...
cd /d "%~dp0.."
python scripts/setup_models.py

REM 7. Done
echo.
echo ============================================================
echo  Setup complete!
echo.
echo  To start the app, open TWO terminals:
echo.
echo  Terminal 1 (backend):
echo    cd backend
echo    uvicorn main:app --reload
echo.
echo  Terminal 2 (frontend):
echo    cd frontend
echo    npm run dev
echo.
echo  Then open: http://localhost:3000
echo ============================================================
pause
