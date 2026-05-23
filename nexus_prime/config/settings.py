"""
NEXUS PRIME - Central Configuration
"""
import os
import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional

try:
    import yaml
except ImportError:
    yaml = None

NEXUS_HOME = Path(os.environ.get("NEXUS_HOME", Path.home() / ".nexus-prime"))
CONFIG_FILE = NEXUS_HOME / "config.yaml"
STATE_FILE = NEXUS_HOME / "state" / "runtime_state.json"

@dataclass
class ModelConfig:
    provider: str = "ollama"
    model: str = "llama3.2"
    base_url: str = "http://localhost:11434"
    api_key: str = ""
    timeout: int = 120
    max_retries: int = 3
    temperature: float = 0.7
    max_tokens: int = 4096

@dataclass
class RuntimeMode:
    mode: str = "reduced"
    max_agents: int = 2
    max_concurrent_tasks: int = 2
    memory_limit_mb: int = 512
    enable_gpu: bool = False
    enable_browser: bool = True
    enable_computer_control: bool = False

@dataclass
class SecurityConfig:
    auth_enabled: bool = True
    whitelist_enabled: bool = True
    allowed_paths: list = field(default_factory=lambda: [str(Path.home())])
    blocked_commands: list = field(default_factory=lambda: ["rm -rf /", "mkfs", "dd if="])
    sandbox_code: bool = True
    audit_logging: bool = True
    dangerous_capabilities_disabled: bool = True

@dataclass
class ChannelConfig:
    cli_enabled: bool = True
    web_enabled: bool = True
    web_host: str = "127.0.0.1"
    web_port: int = 7860
    rest_api_enabled: bool = True
    rest_api_port: int = 8765
    websocket_enabled: bool = True
    websocket_port: int = 8766
    discord_enabled: bool = False
    discord_token: str = ""
    telegram_enabled: bool = False
    telegram_token: str = ""
    slack_enabled: bool = False
    slack_token: str = ""

@dataclass
class MemoryConfig:
    short_term_max: int = 20
    episodic_max: int = 1000
    semantic_max: int = 5000
    vector_db_path: str = str(NEXUS_HOME / "memory" / "vector_db")
    auto_summarize: bool = True
    auto_prune: bool = True
    importance_threshold: float = 0.3

@dataclass
class NexusConfig:
    version: str = "0.1.0"
    debug: bool = False
    log_level: str = "INFO"
    log_dir: str = str(NEXUS_HOME / "logs")
    data_dir: str = str(NEXUS_HOME / "data")
    model: ModelConfig = field(default_factory=ModelConfig)
    runtime: RuntimeMode = field(default_factory=RuntimeMode)
    security: SecurityConfig = field(default_factory=SecurityConfig)
    channels: ChannelConfig = field(default_factory=ChannelConfig)
    memory: MemoryConfig = field(default_factory=MemoryConfig)
    fallback_models: list = field(default_factory=lambda: [
        {"provider": "ollama", "model": "llama3.2:1b", "base_url": "http://localhost:11434"},
        {"provider": "lmstudio", "model": "local", "base_url": "http://localhost:1234/v1"},
    ])

    @classmethod
    def load(cls) -> "NexusConfig":
        cfg = cls()
        if CONFIG_FILE.exists():
            try:
                with open(CONFIG_FILE) as f:
                    if yaml:
                        data = yaml.safe_load(f) or {}
                    else:
                        data = json.load(f)
                cfg._merge(data)
            except Exception as e:
                print(f"[NEXUS] Config load error: {e}, using defaults")
        cfg._apply_env_overrides()
        return cfg

    def _merge(self, data: dict):
        for key, value in data.items():
            if hasattr(self, key) and isinstance(value, dict):
                sub = getattr(self, key)
                for k, v in value.items():
                    if hasattr(sub, k):
                        setattr(sub, k, v)
            elif hasattr(self, key):
                setattr(self, key, value)

    def _apply_env_overrides(self):
        if os.environ.get("NEXUS_MODEL"):
            self.model.model = os.environ["NEXUS_MODEL"]
        if os.environ.get("NEXUS_PROVIDER"):
            self.model.provider = os.environ["NEXUS_PROVIDER"]
        if os.environ.get("NEXUS_BASE_URL"):
            self.model.base_url = os.environ["NEXUS_BASE_URL"]
        if os.environ.get("NEXUS_MODE"):
            self.runtime.mode = os.environ["NEXUS_MODE"]
        if os.environ.get("NEXUS_DEBUG"):
            self.debug = os.environ["NEXUS_DEBUG"].lower() in ("1", "true", "yes")

    def save(self):
        NEXUS_HOME.mkdir(parents=True, exist_ok=True)
        import dataclasses
        def _to_dict(obj):
            return {k: _to_dict(v) if dataclasses.is_dataclass(v) else v
                    for k, v in dataclasses.asdict(obj).items()}
        with open(CONFIG_FILE, "w") as f:
            if yaml:
                yaml.dump(_to_dict(self), f, default_flow_style=False)
            else:
                json.dump(_to_dict(self), f, indent=2)
        print(f"[NEXUS] Config saved to {CONFIG_FILE}")

config = NexusConfig.load()
