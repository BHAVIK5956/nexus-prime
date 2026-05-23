@echo off
cd /d "%~dp0"
echo Starting NEXUS PRIME Web UI...
echo Open http://localhost:7860 in your browser
python -m nexus_prime.main --mode web --port 7860
