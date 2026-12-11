param(
  [Parameter(Mandatory = $true)]
  [string]$SourcePath
)

$dest = Join-Path $PSScriptRoot "..\frontend\src\assets\yardi-logo.webp"
if (-not (Test-Path $SourcePath)) {
  Write-Error "Source file not found: $SourcePath"
  exit 1
}
New-Item -ItemType Directory -Force -Path (Split-Path $dest) | Out-Null
Copy-Item -Force $SourcePath $dest
Write-Host "Copied to $dest"
