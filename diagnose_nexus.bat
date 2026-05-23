@echo off
echo ============================================
echo   NEXUS PRIME - Diagnostics
echo ============================================
echo.

echo [System]
systeminfo | findstr /B /C:"OS Name" /C:"OS Version" /C:"System Type"
echo.

echo [Python]
python --version 2>nul
if %ERRORLEVEL% NEQ 0 echo   NOT FOUND
echo.

echo [pip]
pip --version 2>nul
if %ERRORLEVEL% NEQ 0 echo   NOT FOUND
echo.

echo [Ollama]
curl -s http://localhost:11434/api/tags >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo   RUNNING
    curl -s http://localhost:11434/api/tags 2>nul
) else (
    echo   NOT RUNNING
)
echo.

echo [LM Studio]
curl -s http://localhost:1234/v1/models >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo   RUNNING
) else (
    echo   NOT RUNNING
)
echo.

echo [Dependencies]
pip show aiohttp >nul 2>&1 && echo   aiohttp: OK || echo   aiohttp: MISSING
pip show httpx >nul 2>&1 && echo   httpx: OK || echo   httpx: MISSING
pip show pyyaml >nul 2>&1 && echo   pyyaml: OK || echo   pyyaml: MISSING
echo.

echo [Ports]
netstat -an | findstr ":7860" | findstr "LISTENING" >nul 2>&1
if %ERRORLEVEL% EQU 0 (echo   Port 7860: IN USE) else (echo   Port 7860: FREE)
netstat -an | findstr ":11434" | findstr "LISTENING" >nul 2>&1
if %ERRORLEVEL% EQU 0 (echo   Port 11434: IN USE) else (echo   Port 11434: FREE)
echo.

echo [Config]
set NEXUS_HOME=%USERPROFILE%\.nexus-prime
if exist "%NEXUS_HOME%\config.yaml" (
    echo   Config exists at %NEXUS_HOME%\config.yaml
    type "%NEXUS_HOME%\config.yaml"
) else (
    echo   No config found. Run setup_nexus.bat first.
)
echo.

pause
