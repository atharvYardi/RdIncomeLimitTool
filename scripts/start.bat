@echo off
setlocal
cd /d "%~dp0.."

set API_PORT=8011
set UI_PORT=4211

if not exist "backend\.venv\Scripts\activate.bat" (
  echo Run scripts\setup.bat first.
  pause
  exit /b 1
)

if not exist "frontend\node_modules" (
  echo Run scripts\setup.bat first.
  pause
  exit /b 1
)

echo Starting FastAPI backend on http://127.0.0.1:%API_PORT% ...
start "RD Income API" cmd /c "cd /d "%~dp0..\backend" && call .venv\Scripts\activate.bat && python -m uvicorn app.main:app --host 127.0.0.1 --port %API_PORT%"

timeout /t 3 /nobreak >nul

echo Starting Angular frontend on http://localhost:%UI_PORT% ...
start "RD Income Web" cmd /c "cd /d "%~dp0.." && call scripts\npm-start.bat"

echo.
echo Open: http://localhost:%UI_PORT%
echo API:  http://127.0.0.1:%API_PORT%/api/health
echo Stop: scripts\stop.bat
pause