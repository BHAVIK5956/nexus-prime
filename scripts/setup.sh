#!/bin/bash
# NEXUS PRIME - Linux/macOS Setup
set -e

NEXUS_HOME="${NEXUS_HOME:-$HOME/.nexus-prime}"
export NEXUS_HOME

echo "============================================"
echo "  NEXUS PRIME - Setup Wizard"
echo "============================================"
echo ""

mkdir -p "$NEXUS_HOME"/{logs,data,memory,plugins}

echo "[1/4] Checking Python..."
python3 --version 2>/dev/null || { echo "Python 3 not found"; exit 1; }

echo "[2/4] Installing dependencies..."
pip3 install -q aiohttp httpx pyyaml psutil numpy 2>/dev/null || pip install -q aiohttp httpx pyyaml psutil numpy

echo "[3/4] Checking AI backends..."
if curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
    echo "  Ollama: RUNNING"
    PROVIDER=ollama
else
    echo "  Ollama: NOT RUNNING"
fi
if curl -s http://localhost:1234/v1/models >/dev/null 2>&1; then
    echo "  LM Studio: RUNNING"
    PROVIDER=lmstudio
fi

echo "[4/4] Creating config..."
if [ ! -f "$NEXUS_HOME/config.yaml" ]; then
    cat > "$NEXUS_HOME/config.yaml" << 'CFG'
model:
  provider: ollama
  model: llama3.2
  base_url: http://localhost:11434
runtime:
  mode: reduced
channels:
  cli_enabled: true
  web_enabled: true
  web_port: 7860
  rest_api_enabled: true
  rest_api_port: 8765
security:
  auth_enabled: true
  sandbox_code: true
  dangerous_capabilities_disabled: true
memory:
  short_term_max: 20
  auto_summarize: true
  auto_prune: true
CFG
    echo "  Config created."
fi

echo ""
echo "Setup complete! Run ./scripts/launch.sh to start."
