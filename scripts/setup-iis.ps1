#Requires -RunAsAdministrator
param(
  [int] $Port = 9095,
  [string] $SiteName = 'RdIncomeLimit',
  [string] $AppPoolName = 'RdIncomeLimit',
  [bool] $BindAll = $true,
  [string] $BindAddress = '',
  [switch] $SkipBuild,
  [string] $HttpPlatformHandlerMsi = ''
)

$ErrorActionPreference = 'Stop'
$ToolRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$IisRoot = Join-Path $ToolRoot 'iis'
$BackendRoot = Join-Path $ToolRoot 'backend'
$VenvPython = Join-Path $BackendRoot '.venv\Scripts\python.exe'
$AppCmd = Join-Path $env:windir 'system32\inetsrv\appcmd.exe'

function Write-Step([string] $Message) {
  Write-Host "`n==> $Message" -ForegroundColor Cyan
}

function Ensure-HttpPlatformHandler {
  $dll = Join-Path $env:windir 'System32\inetsrv\httpPlatformHandler.dll'
  if (Test-Path $dll) {
    Write-Host 'HttpPlatformHandler already installed.'
    return
  }

  Write-Step 'Installing HttpPlatformHandler'
  $bundledMsi = Join-Path $ToolRoot 'iis\installers\HttpPlatformHandler_amd64.msi'
  $msiPath = Join-Path $env:TEMP 'HttpPlatformHandler_amd64.msi'

  if ($HttpPlatformHandlerMsi -and (Test-Path $HttpPlatformHandlerMsi)) {
    Copy-Item -Path $HttpPlatformHandlerMsi -Destination $msiPath -Force
  } elseif (Test-Path $bundledMsi) {
    Copy-Item -Path $bundledMsi -Destination $msiPath -Force
  } else {
    # Direct download.microsoft.com links often return 400; official fwlink still works.
    $msiUrls = @(
      'https://go.microsoft.com/fwlink/?LinkId=690721',
      'http://go.microsoft.com/fwlink/?LinkId=690721'
    )
    $downloaded = $false
    foreach ($msiUrl in $msiUrls) {
      try {
        Write-Host "Downloading: $msiUrl"
        Invoke-WebRequest -Uri $msiUrl -OutFile $msiPath -UseBasicParsing
        if ((Get-Item $msiPath).Length -gt 100000) {
          $downloaded = $true
          break
        }
      } catch {
        Write-Host "Download failed: $($_.Exception.Message)" -ForegroundColor Yellow
      }
    }
    if (-not $downloaded) {
      throw @"
Could not download HttpPlatformHandler.
Download the x64 installer manually from:
  https://www.iis.net/downloads/microsoft/httpplatformhandler
Save it as:
  $bundledMsi
Then re-run this script, or pass:
  -HttpPlatformHandlerMsi 'C:\path\to\HttpPlatformHandler_amd64.msi'
"@
    }
  }

  $p = Start-Process -FilePath 'msiexec.exe' -ArgumentList "/i `"$msiPath`" /qn /norestart" -Wait -PassThru
  if ($p.ExitCode -notin 0, 3010) {
    throw "HttpPlatformHandler install failed with exit code $($p.ExitCode)"
  }
  if (-not (Test-Path $dll)) {
    throw 'HttpPlatformHandler install finished but the module is still missing. Reboot IIS (iisreset) and try again.'
  }
}

function Write-WebConfig {
  Write-Step 'Writing iis\web.config'
  $templatePath = Join-Path $IisRoot 'web.config.template'
  $outPath = Join-Path $IisRoot 'web.config'
  $content = Get-Content -Raw -Path $templatePath
  $content = $content -replace '__APP_ROOT__', $ToolRoot
  Set-Content -Path $outPath -Value $content -Encoding UTF8
}

function Ensure-ProductionBuild {
  if ($SkipBuild) { return }
  $dist = Join-Path $ToolRoot 'frontend\dist\rd-income-limit-web\browser\index.html'
  if (Test-Path $dist) {
    Write-Host "Frontend build OK: $dist"
    return
  }
  Write-Step 'Building Angular (production)'
  & (Join-Path $ToolRoot 'scripts\build-production.bat')
  if ($LASTEXITCODE -ne 0) { throw 'frontend build failed' }
}

function Ensure-BackendReady {
  Write-Step 'Checking backend virtualenv'
  if (-not (Test-Path $VenvPython)) {
    throw "Run scripts\setup.bat first. Missing: $VenvPython"
  }
}

function Ensure-IisSectionUnlock {
  Write-Step 'Unlocking IIS config sections (fixes HTTP 500.19 / 0x80070021)'
  $sections = @(
    'system.webServer/handlers',
    'system.webServer/httpPlatform',
    'system.webServer/security/requestFiltering'
  )
  foreach ($section in $sections) {
    & $AppCmd unlock config /section:$section 2>$null | Out-Null
    Write-Host "  unlocked: $section"
  }
}

function Ensure-AppPoolPermissions {
  Write-Step 'Granting IIS app pool access to app files'
  $identity = "IIS AppPool\$AppPoolName"
  $logs = Join-Path $IisRoot 'logs'
  if (-not (Test-Path $logs)) { New-Item -ItemType Directory -Path $logs -Force | Out-Null }

  $sessionDir = Join-Path $BackendRoot '.rd_sessions'
  $appDataDir = Join-Path $ToolRoot '.rd_appdata'
  foreach ($d in @($sessionDir, $appDataDir, (Join-Path $appDataDir 'Local'), (Join-Path $appDataDir 'Temp'))) {
    if (-not (Test-Path $d)) { New-Item -ItemType Directory -Path $d -Force | Out-Null }
  }
  $grantPaths = @(
    (Join-Path $BackendRoot '.venv'),
    (Join-Path $BackendRoot 'app'),
    (Join-Path $BackendRoot 'tool_logic'),
    $sessionDir,
    $appDataDir,
    (Join-Path $ToolRoot 'frontend\dist'),
    $IisRoot,
    $logs
  )
  foreach ($path in $grantPaths) {
    if (-not (Test-Path $path)) { continue }
    Write-Host "  $path"
    icacls $path /grant "${identity}:(OI)(CI)RX" /T /C /Q | Out-Null
  }
  icacls $logs /grant "${identity}:(OI)(CI)M" /Q | Out-Null
  icacls $sessionDir /grant "${identity}:(OI)(CI)M" /T /C /Q | Out-Null
  icacls $appDataDir /grant "${identity}:(OI)(CI)M" /T /C /Q | Out-Null
}

function Ensure-IisSite {
  Write-Step 'Creating IIS site and app pool'
  & $AppCmd list apppool $AppPoolName 2>$null | Out-Null
  if ($LASTEXITCODE -ne 0) {
    & $AppCmd add apppool /name:$AppPoolName /managedRuntimeVersion:'' /managedPipelineMode:Integrated
  } else {
    & $AppCmd set apppool $AppPoolName /managedRuntimeVersion:'' /managedPipelineMode:Integrated
  }
  & $AppCmd list site $SiteName 2>$null | Out-Null
  if ($LASTEXITCODE -eq 0) {
    & $AppCmd stop site $SiteName 2>$null | Out-Null
    & $AppCmd delete site $SiteName
  }
  $bindingHost = if ($BindAll -or [string]::IsNullOrWhiteSpace($BindAddress)) { '*' } else { $BindAddress }
  $binding = "http/${bindingHost}:${Port}:"
  & $AppCmd add site /name:$SiteName /physicalPath:$IisRoot /bindings:$binding
  & $AppCmd set app $SiteName/ /applicationPool:$AppPoolName
  & $AppCmd set apppool $AppPoolName /processModel.maxProcesses:1
  & $AppCmd set apppool $AppPoolName /processModel.idleTimeout:00:00:00
  & $AppCmd start apppool $AppPoolName
  & $AppCmd start site $SiteName
}

function Ensure-FirewallRule {
  Write-Step "Firewall: allow inbound TCP $Port"
  $ruleName = "RD Income Limit IIS ($Port)"
  if (Get-NetFirewallRule -DisplayName $ruleName -ErrorAction SilentlyContinue) { return }
  New-NetFirewallRule -DisplayName $ruleName -Direction Inbound -Action Allow -Protocol TCP -LocalPort $Port | Out-Null
}

function Show-AccessUrls {
  Write-Step 'Done'
  Get-NetIPAddress -AddressFamily IPv4 |
    Where-Object { $_.IPAddress -notlike '127.*' } |
    ForEach-Object { Write-Host "  http://$($_.IPAddress):${Port}/" -ForegroundColor Green }
  Write-Host "  http://localhost:${Port}/"
  Write-Host "  Health: /api/health   Logs: iis\logs\stdout_*.log"
}

Ensure-HttpPlatformHandler
Ensure-IisSectionUnlock
Ensure-BackendReady
Ensure-ProductionBuild
Write-WebConfig
Ensure-FirewallRule
Ensure-IisSite
Ensure-AppPoolPermissions
& $AppCmd recycle apppool $AppPoolName 2>$null | Out-Null
Show-AccessUrls