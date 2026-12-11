@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0..\frontend"

call "%~dp0ensure-node.bat"
if errorlevel 1 exit /b 1

echo Starting Angular ^(see package.json start script for port^) ...
call npm start
exit /b %ERRORLEVEL%
