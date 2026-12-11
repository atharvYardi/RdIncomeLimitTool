@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0.."

echo ============================================
echo  RD Income Limit Web - Setup
echo ============================================
echo.

where python >nul 2>&1
if errorlevel 1 (
  echo ERROR: Python is not installed or not on PATH.
  exit /b 1
)

where node >nul 2>&1
if errorlevel 1 (
  echo ERROR: Node.js is not installed or not on PATH.
  exit /b 1
)

call "%~dp0ensure-node.bat"
if errorlevel 1 exit /b 1

if not exist "..\RD_Income_Limit_Tool\run_tool.py" (
  echo ERROR: RD desktop tool not found at ..\RD_Income_Limit_Tool
  exit /b 1
)

if not exist "backend\.venv" (
  python -m venv backend\.venv
)

call backend\.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
pip install -r ..\RD_Income_Limit_Tool\requirements.txt

cd frontend
call npm install
cd ..

call backend\.venv\Scripts\activate.bat
python -m pytest -q tests\test_api_smoke.py
echo Setup finished. Run scripts\start.bat
exit /b 0
