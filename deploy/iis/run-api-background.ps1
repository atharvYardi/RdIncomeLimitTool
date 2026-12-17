param(
    [Parameter(Mandatory = $true)]
    [string] $ProjectRoot,
    [int] $Port = 19095
)

$ErrorActionPreference = "Stop"
$BackendRoot = Join-Path $ProjectRoot "backend"
$PythonExe = Join-Path $BackendRoot ".venv\Scripts\python.exe"
$DistDir = Join-Path $ProjectRoot "frontend\dist\rd-income-limit-web\browser"
$AppDataLocal = Join-Path $BackendRoot "appdata\Local"
$AppDataTemp = Join-Path $BackendRoot "appdata\Temp"

if (-not (Test-Path -LiteralPath $PythonExe)) {
    throw "Missing venv: $PythonExe"
}

foreach ($d in @($AppDataLocal, $AppDataTemp)) {
    if (-not (Test-Path $d)) { New-Item -ItemType Directory -Path $d -Force | Out-Null }
}

$env:LOCALAPPDATA = $AppDataLocal
$env:TEMP = $AppDataTemp
$env:TMP = $AppDataTemp
$env:RD_INCOME_ENV = "production"
$env:RD_INCOME_SERVE_FRONTEND = "1"
$env:RD_INCOME_ENABLE_DOCS = "0"
$env:RD_INCOME_FRONTEND_DIST = $DistDir
$env:RD_INCOME_TOOL_ALLOW_LOCAL_MASTERS = "1"
$env:RD_INCOME_TOOL_USE_ONEDRIVE_SYNC = "0"
$env:RD_INCOME_TOOL_FILTER_PATH = Join-Path $BackendRoot "tool_logic\Filter\Filter.xlsx"
$env:RD_INCOME_TOOL_INCOME_MASTER_PATH = Join-Path $BackendRoot "tool_logic\RD_IncomeLimits_Consolidated_2020-2026.xlsx"
$env:RD_INCOME_TOOL_HUD_MAPPING_PATH = Join-Path $BackendRoot "tool_logic\Master_Sheet_Hud_Metro_Area_Names.xlsx"

Set-Location $BackendRoot
& $PythonExe -m uvicorn app.main:app --host 127.0.0.1 --port $Port