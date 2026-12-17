#Requires -RunAsAdministrator
# Grants the RdIncomeLimit app pool write access to session/cache folders.
$ToolRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$BackendRoot = Join-Path $ToolRoot 'backend'
$AppPoolName = 'RdIncomeLimit'
$identity = "IIS AppPool\$AppPoolName"
$paths = @(
  (Join-Path $BackendRoot '.rd_sessions'),
  (Join-Path $ToolRoot '.rd_appdata'),
  (Join-Path $ToolRoot '.rd_appdata\Local'),
  (Join-Path $ToolRoot '.rd_appdata\Temp'),
  (Join-Path $ToolRoot 'iis\logs')
)
foreach ($p in $paths) {
  if (-not (Test-Path $p)) { New-Item -ItemType Directory -Path $p -Force | Out-Null }
  icacls $p /grant "${identity}:(OI)(CI)M" /T /C /Q
}
& "$env:windir\system32\inetsrv\appcmd.exe" recycle apppool $AppPoolName
Write-Host 'Permissions updated and app pool recycled.' -ForegroundColor Green