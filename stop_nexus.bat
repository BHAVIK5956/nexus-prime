@echo off
echo Stopping NEXUS PRIME...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq NEXUS*" 2>nul
echo Done.
