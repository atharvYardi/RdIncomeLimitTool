#Requires -RunAsAdministrator
<#
.SYNOPSIS
  Host RD Income Limit on IIS (IP + port). Same pattern as HOME Rent deploy/iis.
#>
[CmdletBinding()]
param(
    [string] $ProjectRoot = "",
    [string] $BindingIp = "",
    [int] $Port = 9095,
    [string] $SiteName = "RdIncomeLimit",
    [string] $AppPoolName = "RdIncomeLimit",
    [int] $BackendPort = 19095
)

$ErrorActionPreference = "Stop"

function Write-Step([string] $Message) {
    Write-Host ""
    Write-Host "==> $Message" -ForegroundColor Cyan
}

function Get-DefaultBindingIp {
    $addr = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
        Where-Object { $_.IPAddress -notlike "127.*" -and $_.PrefixOrigin -ne "WellKnown" } |
        Select-Object -First 1 -ExpandProperty IPAddress
    if ($addr) { return $addr }
    return "*"
}

function Test-HttpPlatformHandler {
    Import-Module WebAdministration -ErrorAction Stop | Out-Null
    return $null -ne (Get-WebGlobalModule -Name "HttpPlatformHandler" -ErrorAction SilentlyContinue)
}

function Test-UrlRewrite {
    Import-Module WebAdministration -ErrorAction Stop | Out-Null
    return $null -ne (Get-WebGlobalModule -Name "RewriteModule" -ErrorAction SilentlyContinue)
}

function Enable-ArrProxy {
    & "$env:Windir\System32\inetsrv\appcmd.exe" set config -section:system.webServer/proxy /enabled:"True" /commit:apphost | Out-Null
}

function Unlock-IisSections {
    $AppCmd = Join-Path $env:Windir "System32\inetsrv\appcmd.exe"
    foreach ($section in @(
            "system.webServer/handlers",
            "system.webServer/httpPlatform",
            "system.webServer/security/requestFiltering"
        )) {
        & $AppCmd unlock config /section:$section 2>$null | Out-Null
    }
}

function Ensure-HttpPlatformHandler {
    $dll = Join-Path $env:windir "System32\inetsrv\httpPlatformHandler.dll"
    if (Test-Path $dll) { return }
    Write-Step "Installing HttpPlatformHandler"
    $msiPath = Join-Path $env:TEMP "HttpPlatformHandler_amd64.msi"
    Invoke-WebRequest -Uri "https://go.microsoft.com/fwlink/?LinkId=690721" -OutFile $msiPath -UseBasicParsing
    $p = Start-Process msiexec.exe -ArgumentList "/i `"$msiPath`" /qn /norestart" -Wait -PassThru
    if ($p.ExitCode -notin 0, 3010) { throw "HttpPlatformHandler install failed (exit $($p.ExitCode))" }
}

function New-RdWebConfig {
    param(
        [string] $TemplatePath,
        [string] $DestinationPath,
        [hashtable] $Replacements
    )
    $xml = Get-Content -LiteralPath $TemplatePath -Raw -Encoding UTF8
    foreach ($key in $Replacements.Keys) {
        $xml = $xml.Replace("{{$key}}", $Replacements[$key])
    }
    $utf8NoBom = New-Object System.Text.UTF8Encoding $false
    [System.IO.File]::WriteAllText($DestinationPath, $xml, $utf8NoBom)
}

function Register-RdApiTask {
    param([string] $ProjectRoot, [int] $BackendPort, [string] $ScriptDir)
    $taskName = "RdIncomeLimit-API"
    $runner = Join-Path $ScriptDir "run-api-background.ps1"
    $argList = "-NoProfile -ExecutionPolicy Bypass -File `"$runner`" -ProjectRoot `"$ProjectRoot`" -Port $BackendPort"
    $action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $argList
    $trigger = New-ScheduledTaskTrigger -AtStartup
    $principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue
    Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Principal $principal | Out-Null
    Start-ScheduledTask -TaskName $taskName
    Write-Host "Started scheduled task '$taskName' (uvicorn on 127.0.0.1:$BackendPort)"
}

function New-ExtraEnvXml {
    param([string] $BackendRoot)
    $local = Join-Path $BackendRoot "appdata\Local"
    $temp = Join-Path $BackendRoot "appdata\Temp"
    $filter = Join-Path $BackendRoot "tool_logic\Filter\Filter.xlsx"
    $income = Join-Path $BackendRoot "tool_logic\RD_IncomeLimits_Consolidated_2020-2026.xlsx"
    $hud = Join-Path $BackendRoot "tool_logic\Master_Sheet_Hud_Metro_Area_Names.xlsx"
    return @"
        <environmentVariable name="LOCALAPPDATA" value="$local" />
        <environmentVariable name="TEMP" value="$temp" />
        <environmentVariable name="TMP" value="$temp" />
        <environmentVariable name="RD_INCOME_TOOL_ALLOW_LOCAL_MASTERS" value="1" />
        <environmentVariable name="RD_INCOME_TOOL_USE_ONEDRIVE_SYNC" value="0" />
        <environmentVariable name="RD_INCOME_TOOL_FILTER_PATH" value="$filter" />
        <environmentVariable name="RD_INCOME_TOOL_INCOME_MASTER_PATH" value="$income" />
        <environmentVariable name="RD_INCOME_TOOL_HUD_MAPPING_PATH" value="$hud" />
"@
}

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $ProjectRoot) {
    $ProjectRoot = (Resolve-Path (Join-Path $ScriptDir "..\..")).Path
}
$ProjectRoot = (Resolve-Path $ProjectRoot).Path

$BackendRoot = Join-Path $ProjectRoot "backend"
$PythonExe = Join-Path $BackendRoot ".venv\Scripts\python.exe"
$DistDir = Join-Path $ProjectRoot "frontend\dist\rd-income-limit-web\browser"
$DistIndex = Join-Path $DistDir "index.html"
$LogsDir = Join-Path $BackendRoot "logs"
$ProxyRoot = Join-Path $ScriptDir "proxy-site"
$AppDataLocal = Join-Path $BackendRoot "appdata\Local"
$AppDataTemp = Join-Path $BackendRoot "appdata\Temp"

Write-Step "Project root: $ProjectRoot"

if (-not (Test-Path -LiteralPath $PythonExe)) {
    throw "Python venv not found at $PythonExe. Run scripts\setup-vm.bat first."
}
if (-not (Test-Path -LiteralPath $DistIndex)) {
    throw "Production UI not built ($DistIndex missing). Run scripts\setup-vm.bat first."
}

if (-not $BindingIp) {
    $BindingIp = Get-DefaultBindingIp
}

foreach ($d in @($LogsDir, $AppDataLocal, $AppDataTemp)) {
    if (-not (Test-Path -LiteralPath $d)) {
        New-Item -ItemType Directory -Path $d -Force | Out-Null
    }
}

Unlock-IisSections
Ensure-HttpPlatformHandler

Import-Module WebAdministration -ErrorAction Stop

$useHttpPlatform = Test-HttpPlatformHandler
$mode = if ($useHttpPlatform) { "HttpPlatform" } else { "ReverseProxy" }
Write-Step "IIS mode: $mode"

if ($mode -eq "ReverseProxy") {
    if (-not (Test-UrlRewrite)) {
        throw "Install HttpPlatformHandler or URL Rewrite + ARR. See deploy\iis\README.md"
    }
    Enable-ArrProxy
    if (-not (Test-Path -LiteralPath $ProxyRoot)) {
        New-Item -ItemType Directory -Path $ProxyRoot -Force | Out-Null
    }
    New-RdWebConfig `
        -TemplatePath (Join-Path $ScriptDir "web.config.reverse-proxy.template") `
        -DestinationPath (Join-Path $ProxyRoot "web.config") `
        -Replacements @{ BACKEND_PORT = "$BackendPort" }
    $physicalPath = $ProxyRoot
    Register-RdApiTask -ProjectRoot $ProjectRoot -BackendPort $BackendPort -ScriptDir $ScriptDir
} else {
    $physicalPath = $BackendRoot
    $envFile = Join-Path $BackendRoot ".env"
    if (Test-Path -LiteralPath $envFile) {
        Write-Host "Using existing backend\.env"
    } elseif (Test-Path -LiteralPath (Join-Path $BackendRoot ".env.vm.example")) {
        Copy-Item (Join-Path $BackendRoot ".env.vm.example") $envFile
        Write-Host "Created backend\.env from .env.vm.example"
    }
    New-RdWebConfig `
        -TemplatePath (Join-Path $ScriptDir "web.config.template") `
        -DestinationPath (Join-Path $BackendRoot "web.config") `
        -Replacements @{
            PYTHON_EXE     = $PythonExe
            FRONTEND_DIST  = $DistDir
            EXTRA_ENV_VARS = (New-ExtraEnvXml -BackendRoot $BackendRoot)
        }
}

Write-Step "Configuring app pool '$AppPoolName'"
if (Test-Path "IIS:\AppPools\$AppPoolName") {
    Remove-WebAppPool -Name $AppPoolName
}
New-WebAppPool -Name $AppPoolName | Out-Null
Set-ItemProperty "IIS:\AppPools\$AppPoolName" -Name managedRuntimeVersion -Value ""
Set-ItemProperty "IIS:\AppPools\$AppPoolName" -Name startMode -Value "AlwaysRunning"
Set-ItemProperty "IIS:\AppPools\$AppPoolName" -Name processModel.idleTimeout -Value ([TimeSpan]::FromMinutes(0))
Set-ItemProperty "IIS:\AppPools\$AppPoolName" -Name processModel.maxProcesses -Value 1

Write-Step "Configuring site '$SiteName' on http://${BindingIp}:$Port"
if (Test-Path "IIS:\Sites\$SiteName") {
    Remove-Website -Name $SiteName
}
New-Website -Name $SiteName -Port $Port -IPAddress $BindingIp -PhysicalPath $physicalPath -ApplicationPool $AppPoolName | Out-Null
Start-Website -Name $SiteName

Write-Step "Permissions for IIS app pool (same as HOME Rent)"
$identity = "IIS AppPool\$AppPoolName"
icacls $ProjectRoot /grant "IIS_IUSRS:(OI)(CI)RX" /T /C /Q | Out-Null
icacls $ProjectRoot /grant "${identity}:(OI)(CI)RX" /T /C /Q | Out-Null
if ($mode -eq "HttpPlatform") {
    icacls $BackendRoot /grant "${identity}:(OI)(CI)M" /T /C /Q | Out-Null
}

$firewallName = "RD Income Limit IIS ($Port)"
if (Get-NetFirewallRule -DisplayName $firewallName -ErrorAction SilentlyContinue) {
    Remove-NetFirewallRule -DisplayName $firewallName
}
New-NetFirewallRule -DisplayName $firewallName -Direction Inbound -Action Allow -Protocol TCP -LocalPort $Port | Out-Null

$hostLine = if ($BindingIp -eq "*") { "<this-server-ip>" } else { $BindingIp }
Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host " RD Income Limit is hosted on IIS"
Write-Host "   http://${hostLine}:$Port"
Write-Host "   http://localhost:$Port"
Write-Host "   Health: http://localhost:$Port/api/health"
Write-Host " Mode: $mode"
Write-Host "============================================" -ForegroundColor Green