@echo off
echo ============================================================
echo  AI Avatar Studio — Modal.com Deployment
echo ============================================================
echo.

REM 1. Check Python
python --version >nul 2>&1 || py --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found.
    echo Install from https://python.org then re-run this script.
    pause & exit /b 1
)

REM 2. Install / upgrade Modal
echo [1/3] Installing Modal CLI...
pip install modal --upgrade -q

REM 3. Authenticate (opens browser first time)
echo.
echo [2/3] Authenticating with Modal...
echo       A browser window will open — sign up / log in at modal.com (it's free).
modal token new

REM 4. Deploy
echo.
echo [3/3] Deploying backend to Modal (builds Docker image ~5-10 min first time)...
cd /d "%~dp0.."
modal deploy backend/modal_app.py

echo.
echo ============================================================
echo  Deployment complete!
echo.
echo  Your permanent backend URL is printed above.
echo  It looks like:
echo    https://YOUR-ORG--ai-avatar-studio-avatarbackend-web.modal.run
echo.
echo  Copy it, open your Vercel frontend, click the Backend
echo  gear icon, and paste it in.
echo ============================================================
pause
