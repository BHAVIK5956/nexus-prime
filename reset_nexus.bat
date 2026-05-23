@echo off
echo ============================================
echo   NEXUS PRIME - Reset
echo ============================================
echo.
echo This will reset NEXUS PRIME configuration and data.
set /p CONFIRM="Are you sure? (type 'yes' to confirm): "
if /i "%CONFIRM%" NEQ "yes" (
    echo Cancelled.
    goto :end
)

set NEXUS_HOME=%USERPROFILE%\.nexus-prime
if exist "%NEXUS_HOME%" (
    rmdir /s /q "%NEXUS_HOME%"
    echo Removed %NEXUS_HOME%
)
echo.
echo NEXUS PRIME has been reset.
echo Run setup_nexus.bat to configure again.

:end
pause
