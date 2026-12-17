@echo off
setlocal
cd /d "%~dp0"

echo.
echo RD Income Limit - IIS setup (requires Administrator)
echo.
echo Edit BIND_IP and PORT below if needed, then confirm the UAC prompt.
echo.

set "BIND_IP=10.242.226.22"
set "PORT=9095"

powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup-iis.ps1" -BindingIp "%BIND_IP%" -Port %PORT%
echo.
pause
exit /b %ERRORLEVEL%