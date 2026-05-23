@echo off
echo ============================================
echo   NEXUS PRIME - Local AI Operating Layer
echo ============================================
echo.

set NEXUS_HOME=%USERPROFILE%\.nexus-prime
set NEXUS_MODE=reduced

:: Check Python
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.10+ from https://python.org
    echo.
    pause
    exit /b 1
)

:: Check for Ollama
curl -s http://localhost:11434/api/tags >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] Ollama detected and running.
    set NEXUS_PROVIDER=ollama
    set NEXUS_BASE_URL=http://localhost:11434
    goto :start
)

:: Check for LM Studio
curl -s http://localhost:1234/v1/models >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [OK] LM Studio detected and running.
    set NEXUS_PROVIDER=lmstudio
    set NEXUS_BASE_URL=http://localhost:1234/v1
    goto :start
)

echo [WARN] No local AI backend detected.
echo NEXUS PRIME requires Ollama or LM Studio.
echo.
echo Install Ollama: https://ollama.com/download
echo Install LM Studio: https://lmstudio.ai
echo.
echo Pull a lightweight model with: ollama pull llama3.2:1b
echo.
set /p CONTINUE="Continue anyway? (y/n): "
if /i "%CONTINUE%" NEQ "y" exit /b 1

:start
echo.
echo Starting NEXUS PRIME...
echo Mode: %NEXUS_MODE%
echo.

:: Install dependencies if needed
if not exist "%NEXUS_HOME%\deps_installed" (
    echo Installing dependencies...
    pip install -q aiohttp httpx pyyaml psutil numpy 2>nul
    echo. > "%NEXUS_HOME%\deps_installed"
)

:: Launch
cd /d "%~dp0"
python -m nexus_prime.main --mode cli

echo.
echo NEXUS PRIME has stopped.
pause
