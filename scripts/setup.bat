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

if not exist "backend\tool_logic\rd_income_tool\__init__.py" (
  echo ERROR: Bundled tool logic not found at backend\tool_logic
  exit /b 1
)

if not exist "backend\.venv" (
  python -m venv backend\.venv
)

call backend\.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r backend\requirements.txt

cd frontend
call npm install
cd ..

call backend\.venv\Scripts\activate.bat
python -m pytest -q tests\test_api_smoke.py
echo Setup finished. Run scripts\start.bat
exit /b 0
