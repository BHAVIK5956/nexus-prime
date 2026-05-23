#!/bin/bash
echo "============================================"
echo "  NEXUS PRIME - Diagnostics"
echo "============================================"
echo ""

echo "[Python]"; python3 --version 2>/dev/null || echo "NOT FOUND"
echo ""; echo "[pip]"; pip3 --version 2>/dev/null || echo "NOT FOUND"
echo ""; echo "[Ollama]"; curl -s http://localhost:11434/api/tags >/dev/null 2>&1 && echo "RUNNING" || echo "NOT RUNNING"
echo ""; echo "[LM Studio]"; curl -s http://localhost:1234/v1/models >/dev/null 2>&1 && echo "RUNNING" || echo "NOT RUNNING"
echo ""; echo "[aiohttp]"; pip3 show aiohttp >/dev/null 2>&1 && echo "OK" || echo "MISSING"
echo "[httpx]"; pip3 show httpx >/dev/null 2>&1 && echo "OK" || echo "MISSING"
echo "[pyyaml]"; pip3 show pyyaml >/dev/null 2>&1 && echo "OK" || echo "MISSING"
echo ""; echo "[Port 7860]"; ss -tlnp 2>/dev/null | grep :7860 >/dev/null 2>&1 && echo "IN USE" || echo "FREE"
echo "[Port 11434]"; ss -tlnp 2>/dev/null | grep :11434 >/dev/null 2>&1 && echo "IN USE" || echo "FREE"
echo ""
NEXUS_HOME="${NEXUS_HOME:-$HOME/.nexus-prime}"
if [ -f "$NEXUS_HOME/config.yaml" ]; then
    echo "[Config]"; cat "$NEXUS_HOME/config.yaml"
else
    echo "[Config] Not found. Run setup first."
fi
