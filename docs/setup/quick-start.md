# Quick Start Guide

## Windows (Easiest)

1. Download ZIP from GitHub
2. Extract to any folder
3. Double-click `setup_nexus.bat`
4. Double-click `launch_nexus.bat`

## Prerequisites

### Install Ollama (Recommended)
- Windows: Download from https://ollama.com/download
- Linux: `curl -fsSL https://ollama.com/install.sh | sh`
- macOS: Download from https://ollama.com/download

### Pull a Model
```bash
ollama pull llama3.2:1b  # Lightweight, good for 4GB RAM
# or
ollama pull llama3.2     # Better quality, needs 8GB+ RAM
```

### Install Python 3.10+
- Download from https://python.org
- Make sure "Add to PATH" is checked during installation

## First Run

On first run, NEXUS PRIME will:
1. Detect your hardware and set runtime mode
2. Check for Ollama/LM Studio
3. Install required Python packages
4. Create default configuration
5. Start the CLI interface

## Troubleshooting

### "Python not found"
Install Python from https://python.org and ensure it's in PATH.

### "No AI backend detected"
Install Ollama from https://ollama.com/download and start it.

### "Port 7860 is busy"
NEXUS PRIME will try the next available port automatically.

### Run Diagnostics
Double-click `diagnose_nexus.bat` to see system status.
