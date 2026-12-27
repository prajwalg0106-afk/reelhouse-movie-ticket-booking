@echo off
setlocal
cd /d "%~dp0"
set DEMO_MODE=0
if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv
  if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
echo.
echo Reelhouse is starting with its local SQLite database.
echo Your data will be saved in instance\reelhouse.sqlite3.
echo Keep this window open and open http://127.0.0.1:5000
echo.
".venv\Scripts\python.exe" app.py
goto end
:failed
echo Setup failed. Check Python installation and internet access for package installation.
pause
:end
endlocal
