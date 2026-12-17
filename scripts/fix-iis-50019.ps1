#Requires -RunAsAdministrator
# Fixes HTTP 500.19 (0x80070021) — handlers section locked at server level.
$AppCmd = Join-Path $env:windir 'system32\inetsrv\appcmd.exe'
$AppPoolName = 'RdIncomeLimit'

Write-Host 'Unlocking IIS sections for HttpPlatformHandler...' -ForegroundColor Cyan
foreach ($section in @(
    'system.webServer/handlers',
    'system.webServer/httpPlatform',
    'system.webServer/security/requestFiltering'
  )) {
  & $AppCmd unlock config /section:$section
}

& $AppCmd recycle apppool $AppPoolName 2>$null
Write-Host 'Done. Refresh http://<your-ip>:9095/' -ForegroundColor Green