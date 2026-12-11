@echo off
setlocal
cd /d "%~dp0.."

if not exist "frontend\node_modules" (
  echo Run scripts\setup.bat first.
  exit /b 1
)

echo Building Angular (production)...
cd frontend
call npm run build
if errorlevel 1 exit /b 1
cd ..

echo.
echo Build output: frontend\dist\rd-income-limit-web\browser
echo To serve: set RD_INCOME_SERVE_FRONTEND=1 and start uvicorn on port 8011
exit /b 0