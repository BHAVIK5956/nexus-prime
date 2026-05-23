#!/bin/bash
# NEXUS PRIME - Linux/macOS Launcher
set -e

NEXUS_HOME="${NEXUS_HOME:-$HOME/.nexus-prime}"
export NEXUS_HOME

echo "============================================"
echo "  NEXUS PRIME - Local AI Operating Layer"
echo "============================================"
echo ""

# Check Python
if ! command -v python3 &>/dev/null; then
    echo "[ERROR] Python 3 not found. Install Python 3.10+."
    exit 1
fi
echo "[OK] $(python3 --version)"

# Check backends
BACKEND_FOUND=0
if curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
    echo "[OK] Ollama detected"
    BACKEND_FOUND=1
    export NEXUS_PROVIDER=ollama
fi
if curl -s http://localhost:1234/v1/models >/dev/null 2>&1; then
    echo "[OK] LM Studio detected"
    BACKEND_FOUND=1
    export NEXUS_PROVIDER=lmstudio
fi
if [ "$BACKEND_FOUND" -eq 0 ]; then
    echo "[WARN] No local AI backend detected."
    echo "Install Ollama: https://ollama.com/download"
fi

# Install deps
mkdir -p "$NEXUS_HOME"
if [ ! -f "$NEXUS_HOME/deps_installed" ]; then
    echo "Installing dependencies..."
    pip3 install -q aiohttp httpx pyyaml psutil numpy 2>/dev/null || pip install -q aiohttp httpx pyyaml psutil numpy
    touch "$NEXUS_HOME/deps_installed"
fi

echo ""
echo "Starting NEXUS PRIME..."
cd "$(dirname "$0")/.."
python3 -m nexus_prime.main --mode cli
