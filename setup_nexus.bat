@echo off
echo ============================================
echo   NEXUS PRIME - Setup Wizard
echo ============================================
echo.

set NEXUS_HOME=%USERPROFILE%\.nexus-prime
mkdir "%NEXUS_HOME%" 2>nul
mkdir "%NEXUS_HOME%\logs" 2>nul
mkdir "%NEXUS_HOME%\data" 2>nul
mkdir "%NEXUS_HOME%\memory" 2>nul
mkdir "%NEXUS_HOME%\plugins" 2>nul

echo [1/5] Checking Python...
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo   [FAIL] Python not found. Install from https://python.org
    goto :end
)
echo   [OK] Python found.

echo [2/5] Checking pip...
pip --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo   [FAIL] pip not found.
    goto :end
)
echo   [OK] pip found.

echo [3/5] Installing dependencies...
pip install -q aiohttp httpx pyyaml psutil numpy
echo   [OK] Dependencies installed.

echo [4/5] Checking for AI backends...
set BACKEND_FOUND=0
curl -s http://localhost:11434/api/tags >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo   [OK] Ollama detected.
    set BACKEND_FOUND=1
    set NEXUS_PROVIDER=ollama
)
curl -s http://localhost:1234/v1/models >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo   [OK] LM Studio detected.
    set BACKEND_FOUND=1
    set NEXUS_PROVIDER=lmstudio
)
if %BACKEND_FOUND% EQU 0 (
    echo   [WARN] No AI backend detected.
    echo   Install Ollama from https://ollama.com/download
    echo   Then run: ollama pull llama3.2:1b
)

echo [5/5] Creating default config...
if not exist "%NEXUS_HOME%\config.yaml" (
    (
        echo model:
        echo   provider: %NEXUS_PROVIDER%
        echo   model: llama3.2
        echo   base_url: http://localhost:11434
        echo runtime:
        echo   mode: reduced
        echo channels:
        echo   cli_enabled: true
        echo   web_enabled: true
        echo   web_port: 7860
    ) > "%NEXUS_HOME%\config.yaml"
    echo   [OK] Config created at %NEXUS_HOME%\config.yaml
) else (
    echo   [OK] Config already exists.
)

echo.
echo ============================================
echo   Setup Complete!
echo ============================================
echo.
echo To start NEXUS PRIME:
echo   1. Make sure Ollama or LM Studio is running
echo   2. Double-click launch_nexus.bat
echo.
echo Or from command line:
echo   python -m nexus_prime.main
echo.

:end
pause
