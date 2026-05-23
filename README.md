# NEXUS PRIME

**Local-First Autonomous AI Operating Layer**

NEXUS PRIME is an open-source local AI operating platform that runs entirely on your hardware. No cloud. No paid APIs. No data leaving your machine.

## Quick Start (Windows)

1. Download the ZIP from GitHub and extract it
2. Double-click `setup_nexus.bat` (one-time setup)
3. Double-click `launch_nexus.bat`

That's it.

## Quick Start (Linux/macOS)

```bash
git clone https://github.com/nexus-prime/nexus-prime.git
cd nexus-prime
./scripts/setup.sh
./scripts/launch.sh
```

## Requirements

- Python 3.10+
- 4GB+ RAM (8GB recommended)
- Ollama (recommended) or LM Studio as AI backend

## Install Ollama

```bash
# Windows: Download from https://ollama.com/download
# Linux:
curl -fsSL https://ollama.com/install.sh | sh

# Pull a lightweight model
ollama pull llama3.2:1b
```

## Features

- **Local-first**: Everything runs on your hardware
- **Multi-backend**: Ollama + LM Studio support with auto-detection
- **Multi-agent**: Router, Planner, Executor, Verifier, Critic, Recovery agents
- **Memory system**: Short-term, episodic, semantic, and procedural memory
- **Tool runtime**: Web fetch, file ops, shell, code execution
- **Plugin system**: Extensible with sandboxed plugins
- **Web UI**: Chat, task timeline, agent status, memory inspector, diagnostics
- **Security**: RBAC, audit logging, prompt injection defense, safe defaults
- **Multi-channel**: CLI, Web UI, REST API, WebSocket
- **Windows-first**: One-click launcher for non-technical users

## Architecture

```
nexus_prime/
├── core/           - Runtime, events, model orchestration, scheduler
├── agents/         - Router, Planner, Executor, Verifier, Critic, etc.
├── memory/         - Short-term, episodic, semantic, procedural
├── tools/          - Tool registry, built-in tools
├── security/       - Auth, policies, audit
├── plugins/        - Plugin registry, loader, sandbox
├── api/            - REST API, WebSocket
├── channels/       - CLI interface
├── observability/  - Logging, traces, metrics, health
├── ui/             - Web UI (HTML/CSS/JS)
└── config/         - Configuration system
```

## CLI Commands

```
nexus> help          # Show help
nexus> status        # System status
nexus> agents        # Agent statistics
nexus> model ollama llama3.2  # Switch model
nexus> quit          # Exit
```

## REST API

| Endpoint | Method | Description |
|----------|--------|-------------|
| /api/chat | POST | Send a message |
| /api/health | GET | Health check |
| /api/metrics | GET | System metrics |
| /api/agents | GET | Agent status |
| /api/tools | GET | List tools |
| /api/config | GET | Configuration |
| /ws | WS | WebSocket connection |

## Runtime Modes

| Mode | RAM | Description |
|------|-----|-------------|
| reduced | 4GB+ | Minimal resource usage |
| standard | 8GB+ | Balanced performance |
| enhanced | 16GB+ | Full features with GPU |

## License

MIT License - See LICENSE file
