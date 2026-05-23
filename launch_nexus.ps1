# NEXUS PRIME - PowerShell Launcher
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  NEXUS PRIME - Local AI Operating Layer" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

$NEXUS_HOME = "$env:USERPROFILE\.nexus-prime"
$env:NEXUS_HOME = $NEXUS_HOME

# Check Python
try {
    $pyVer = python --version 2>&1
    Write-Host "[OK] $pyVer" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Python not found. Install from https://python.org" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check backends
$ollamaRunning = $false
$lmstudioRunning = $false
try {
    $r = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -TimeoutSec 3 -ErrorAction Stop
    $ollamaRunning = $true
    Write-Host "[OK] Ollama detected" -ForegroundColor Green
} catch {}
try {
    $r = Invoke-WebRequest -Uri "http://localhost:1234/v1/models" -TimeoutSec 3 -ErrorAction Stop
    $lmstudioRunning = $true
    Write-Host "[OK] LM Studio detected" -ForegroundColor Green
} catch {}

if (-not $ollamaRunning -and -not $lmstudioRunning) {
    Write-Host "[WARN] No local AI backend detected." -ForegroundColor Yellow
    Write-Host "Install Ollama: https://ollama.com/download" -ForegroundColor Yellow
}

# Install deps
if (-not (Test-Path "$NEXUS_HOME\deps_installed")) {
    Write-Host "Installing dependencies..." -ForegroundColor Cyan
    pip install -q aiohttp httpx pyyaml
    New-Item -ItemType File -Path "$NEXUS_HOME\deps_installed" -Force | Out-Null
}

Write-Host ""
Write-Host "Starting NEXUS PRIME..." -ForegroundColor Cyan
Set-Location $PSScriptRoot
python -m nexus_prime.main --mode cli
