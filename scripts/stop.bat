@echo off
echo Stopping RD Income web processes on ports 8011 and 4211 ...

for %%P in (8011 4211) do (
  for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":%%P" ^| findstr "LISTENING"') do taskkill /F /PID %%a 2>nul
)

taskkill /FI "WINDOWTITLE eq RD Income API*" /F 2>nul
taskkill /FI "WINDOWTITLE eq RD Income Web*" /F 2>nul

echo Done.
pause