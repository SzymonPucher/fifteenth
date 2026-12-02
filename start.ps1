<#
.SYNOPSIS
  Starts The Fifteenth's dev server (Vite) and opens the game in your browser.

.EXAMPLE
  .\start.ps1              # http://localhost:5173
  .\start.ps1 -Port 8080   # another port
  .\start.ps1 -Install     # force a fresh npm install first
  .\start.ps1 -Preview     # production build + preview server instead of dev
#>
param(
  [int]$Port = 5173,
  [switch]$Install,
  [switch]$Preview
)

$ErrorActionPreference = 'Stop'
Set-Location -Path $PSScriptRoot

if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
  Write-Host 'Node.js was not found. Install Node 18+ (20 or 22 recommended) from https://nodejs.org and try again.' -ForegroundColor Red
  exit 1
}
Write-Host "Node $(node --version)" -ForegroundColor DarkGray

$needsInstall = $Install -or -not (Test-Path (Join-Path $PSScriptRoot 'node_modules'))
if (-not $needsInstall) {
  # package.json changed since the last install? Reinstall.
  $lock = Join-Path $PSScriptRoot 'node_modules\.package-lock.json'
  if ((Test-Path $lock) -and ((Get-Item 'package.json').LastWriteTime -gt (Get-Item $lock).LastWriteTime)) { $needsInstall = $true }
}
if ($needsInstall) {
  Write-Host 'Installing dependencies (npm install)...' -ForegroundColor Cyan
  npm install
  if ($LASTEXITCODE -ne 0) { Write-Host 'npm install failed.' -ForegroundColor Red; exit $LASTEXITCODE }
}

if ($Preview) {
  Write-Host 'Building...' -ForegroundColor Cyan
  npm run build
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
  Write-Host "Starting preview server on http://localhost:$Port (Ctrl+C to stop)" -ForegroundColor Green
  npx vite preview --port $Port --open
} else {
  Write-Host "Starting The Fifteenth on http://localhost:$Port (Ctrl+C to stop)" -ForegroundColor Green
  npx vite --port $Port --open
}
exit $LASTEXITCODE
