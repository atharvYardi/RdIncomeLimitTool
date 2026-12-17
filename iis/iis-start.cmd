@echo off
setlocal
cd /d "%~dp0..\backend"
if not exist ".venv\Scripts\python.exe" (
  echo RD Income Limit: virtualenv missing. Run scripts\setup.bat first.>&2
  exit /b 1
)

rem IIS app pool identity cannot write under %%SystemRoot%%\...\systemprofile\AppData
set "APP_WRITEDATA=%~dp0..\.rd_appdata"
if not exist "%APP_WRITEDATA%\Local" mkdir "%APP_WRITEDATA%\Local" 2>nul
if not exist "%APP_WRITEDATA%\Temp" mkdir "%APP_WRITEDATA%\Temp" 2>nul
set "LOCALAPPDATA=%APP_WRITEDATA%\Local"
set "TEMP=%APP_WRITEDATA%\Temp"
set "TMP=%APP_WRITEDATA%\Temp"

set "PYTHONPATH=%CD%"
set "RD_INCOME_ENV=production"
set "RD_INCOME_SERVE_FRONTEND=1"
set "RD_INCOME_ENABLE_DOCS=1"

rem Bundled master workbooks (no SharePoint / OneDrive on the server)
set "RD_INCOME_TOOL_ALLOW_LOCAL_MASTERS=1"
set "RD_INCOME_TOOL_USE_ONEDRIVE_SYNC=0"
set "RD_INCOME_TOOL_FILTER_PATH=%CD%\tool_logic\Filter\Filter.xlsx"
set "RD_INCOME_TOOL_INCOME_MASTER_PATH=%CD%\tool_logic\RD_IncomeLimits_Consolidated_2020-2026.xlsx"
set "RD_INCOME_TOOL_HUD_MAPPING_PATH=%CD%\tool_logic\Master_Sheet_Hud_Metro_Area_Names.xlsx"

".venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port %HTTP_PLATFORM_PORT%