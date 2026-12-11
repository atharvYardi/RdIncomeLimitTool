@echo off
rem No setlocal — PATH must persist for the caller (VS Code task / npm-start.bat)

where npm >nul 2>&1
if not errorlevel 1 exit /b 0

if exist "%ProgramFiles%\nodejs\npm.cmd" (
  set "PATH=%ProgramFiles%\nodejs;%PATH%"
)
if exist "%ProgramFiles(x86)%\nodejs\npm.cmd" (
  set "PATH=%ProgramFiles(x86)%\nodejs;%PATH%"
)

if exist "%LOCALAPPDATA%\nodejs\npm.cmd" (
  set "PATH=%LOCALAPPDATA%\nodejs;%PATH%"
)

where npm >nul 2>&1
if not errorlevel 1 exit /b 0

echo.
echo ============================================
echo  Node.js / npm was not found
echo ============================================
echo.
echo The web UI needs Node.js. Python backend can run without it.
echo.
echo 1. Install Node.js LTS ^(64-bit^) from:
echo    https://nodejs.org/
echo.
echo 2. During install, leave "Add to PATH" enabled.
echo.
echo 3. Close ALL VS Code / Cursor windows completely.
echo.
echo 4. Open the project again and run the frontend task.
echo.
echo To verify in a NEW Command Prompt:
echo    node --version
echo    npm --version
echo.
echo Optional: use API only at http://127.0.0.1:8000/docs
echo ============================================
echo.
exit /b 1
