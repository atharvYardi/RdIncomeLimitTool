@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0.."

echo ============================================
echo  RD Income Limit - VM setup (venv + build)
echo ============================================
echo.

call "%~dp0setup.bat"
if errorlevel 1 exit /b 1

echo.
echo Building production Angular bundle...
call "%~dp0build-production.bat"
if errorlevel 1 exit /b 1

if not exist "backend\.env" (
  echo Creating backend\.env from .env.vm.example ...
  copy /Y "backend\.env.vm.example" "backend\.env" >nul
)

echo.
echo ============================================
echo  VM setup finished.
echo  Next: deploy\iis\CONFIGURE-IIS.bat (Administrator)
echo ============================================
exit /b 0