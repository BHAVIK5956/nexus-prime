"""
NEXUS PRIME - Setup Wizard
Guided first-run configuration for beginners and advanced users.
"""
import os
import sys
import time
from pathlib import Path
from typing import Dict, Optional

from nexus_prime.config.settings import config, NexusConfig
from nexus_prime.observability.logs import logger


class SetupWizard:
    """Interactive first-run setup wizard with beginner and advanced modes."""

    def __init__(self):
        from nexus_prime.config.settings import CONFIG_FILE
        self.is_first_run = not CONFIG_FILE.exists()
        self._steps_taken = []

    def run(self) -> NexusConfig:
        """Run the setup wizard and return the configured config."""
        print("\n" + "=" * 60)
        print("  NEXUS PRIME - Setup Wizard")
        print("=" * 60)

        if not self.is_first_run:
            print("\nConfiguration already exists at:", config.CONFIG_FILE)
            resp = input("Reconfigure? (y/n) [n]: ").strip().lower()
            if resp != "y":
                print("Keeping existing configuration.")
                return config

        print("\nWelcome to NEXUS PRIME!")
        print("This wizard will help you configure the system.\n")

        # Step 1: Mode selection
        self._step_mode()

        # Step 2: Hardware detection
        self._step_hardware_detection()

        # Step 3: Backend detection
        self._step_backend_detection()

        # Step 4: Model selection
        self._step_model_selection()

        # Step 5: Channels
        self._step_channels()

        # Step 6: Security
        self._step_security()

        # Step 7: Advanced settings (optional)
        self._step_advanced()

        # Save
        config.save()
        print("\n" + "=" * 60)
        print("  Configuration saved to:", config.CONFIG_FILE)
        print("=" * 60)
        print("\nNEXUS PRIME is ready!")
        print("Start with: python -m nexus_prime.main --mode cli\n")

        return config

    def _ask(self, prompt: str, default: str = None, choices: list = None) -> str:
        """Ask a question with optional default and choices."""
        if default:
            full_prompt = prompt + " [" + default + "]: "
        else:
            full_prompt = prompt + ": "

        while True:
            resp = input(full_prompt).strip()
            if not resp and default:
                return default
            if choices and resp.lower() not in [c.lower() for c in choices]:
                print("  Please choose from: " + ", ".join(choices))
                continue
            return resp

    def _step_mode(self):
        """Step 1: Choose user mode."""
        print("[Step 1/7] User Mode")
        print("  (b) Beginner  - Automatic defaults, minimal setup")
        print("  (a) Advanced   - Full control over all settings")
        mode = self._ask("Mode", default="b", choices=["b", "a", "beginner", "advanced"])
        self._is_beginner = mode in ("b", "beginner")
        self._steps_taken.append("mode=" + ("beginner" if self._is_beginner else "advanced"))
        print()

    def _step_hardware_detection(self):
        """Step 2: Detect hardware."""
        print("[Step 2/7] Hardware Detection")

        try:
            import psutil
            ram_gb = psutil.virtual_memory().total / (1024 ** 3)
            cpu_count = psutil.cpu_count()
            cpu_pct = psutil.cpu_percent(interval=0.5)
        except Exception:
            ram_gb = 8.0
            cpu_count = 4
            cpu_pct = 50.0

        print("  RAM: " + str(round(ram_gb, 1)) + " GB")
        print("  CPUs: " + str(cpu_count))
        print("  CPU Load: " + str(round(cpu_pct)) + "%")

        # Auto-determine mode
        if ram_gb < 6:
            detected = "reduced"
            reason = "low RAM (" + str(round(ram_gb, 1)) + "GB)"
        elif ram_gb < 14:
            detected = "standard"
            reason = "moderate RAM (" + str(round(ram_gb, 1)) + "GB)"
        else:
            detected = "enhanced"
            reason = "high RAM (" + str(round(ram_gb, 1)) + "GB)"

        print("  Detected runtime mode: " + detected + " (" + reason + ")")

        if self._is_beginner:
            config.runtime.mode = detected
            print("  -> Auto-selected: " + detected)
        else:
            mode = self._ask("Runtime mode (reduced/standard/enhanced)", default=detected)
            config.runtime.mode = mode

        # Set concurrency based on mode
        if config.runtime.mode == "reduced":
            config.runtime.max_agents = 2
            config.runtime.max_concurrent_tasks = 2
            config.runtime.memory_limit_mb = 512
        elif config.runtime.mode == "standard":
            config.runtime.max_agents = 4
            config.runtime.max_concurrent_tasks = 4
            config.runtime.memory_limit_mb = 1024
        else:
            config.runtime.max_agents = 8
            config.runtime.max_concurrent_tasks = 6
            config.runtime.memory_limit_mb = 2048

        self._steps_taken.append("hardware=" + config.runtime.mode)
        print()

    def _step_backend_detection(self):
        """Step 3: Detect AI backends."""
        print("[Step 3/7] AI Backend Detection")

        backends = {}

        # Check Ollama
        ollama_url = "http://localhost:11434"
        try:
            import urllib.request
            req = urllib.request.Request(ollama_url + "/api/tags", headers={"User-Agent": "NexusPrime/0.1"})
            with urllib.request.urlopen(req, timeout=3) as resp:
                import json
                data = json.loads(resp.read())
                models = [m["name"] for m in data.get("models", [])]
                if models:
                    backends["ollama"] = {"url": ollama_url, "models": models}
                    print("  [OK] Ollama: " + str(len(models)) + " models")
                    for m in models[:5]:
                        print("       - " + m)
                    if len(models) > 5:
                        print("       ... and " + str(len(models) - 5) + " more")
                else:
                    print("  [WARN] Ollama running but no models installed")
                    print("         Pull a model: ollama pull llama3.2:1b")
        except Exception:
            print("  [NOT FOUND] Ollama not running at " + ollama_url)
            print("              Install: https://ollama.com/download")

        # Check LM Studio
        lmstudio_url = "http://localhost:1234/v1"
        try:
            import urllib.request
            req = urllib.request.Request(lmstudio_url + "/models", headers={"User-Agent": "NexusPrime/0.1"})
            with urllib.request.urlopen(req, timeout=3) as resp:
                import json
                data = json.loads(resp.read())
                models = [m["id"] for m in data.get("data", [])]
                if models:
                    backends["lmstudio"] = {"url": lmstudio_url, "models": models}
                    print("  [OK] LM Studio: " + str(len(models)) + " models")
                    for m in models[:5]:
                        print("       - " + m)
                else:
                    print("  [WARN] LM Studio running but no models loaded")
        except Exception:
            print("  [NOT FOUND] LM Studio not running at " + lmstudio_url)

        if not backends:
            print("\n  [WARN] No AI backends detected!")
            print("  NEXUS PRIME needs at least one backend to function.")
            print("  Recommended: Install Ollama + pull llama3.2:1b")
            print()
            resp = self._ask("Continue anyway? (y/n)", default="y")
            if resp == "n":
                sys.exit(1)
        else:
            # Auto-select primary backend
            if "ollama" in backends:
                primary = "ollama"
                info = backends["ollama"]
            else:
                primary = "lmstudio"
                info = backends[lmstudio_url] = backends["lmstudio"]

            if self._is_beginner:
                config.model.provider = primary
                config.model.base_url = info["url"]
                if info["models"]:
                    config.model.model = info["models"][0]
                print("  -> Auto-selected: " + primary + " (" + config.model.base_url + ")")
            else:
                print("\n  Available backends:")
                for i, (name, info) in enumerate(backends.items()):
                    print("  (" + str(i + 1) + ") " + name + " - " + info["url"])
                idx = self._ask("Select backend", default="1")
                try:
                    primary = list(backends.keys())[int(idx) - 1]
                    info = backends[primary]
                except (ValueError, IndexError):
                    primary = list(backends.keys())[0]
                    info = backends[primary]
                config.model.provider = primary
                config.model.base_url = info["url"]
                if info["models"]:
                    print("  Available models:")
                    for i, m in enumerate(info["models"]):
                        print("  (" + str(i + 1) + ") " + m)
                    midx = self._ask("Select model", default="1")
                    try:
                        config.model.model = info["models"][int(midx) - 1]
                    except (ValueError, IndexError):
                        config.model.model = info["models"][0]

        self._steps_taken.append("backend=" + config.model.provider)
        print()

    def _step_model_selection(self):
        """Step 4: Model role mapping."""
        print("[Step 4/7] Model Roles")

        if self._is_beginner:
            # Auto-assign based on available model
            if "1b" in config.model.model or "3b" in config.model.model:
                print("  Lightweight model detected - using for all roles")
            elif "7b" in config.model.model:
                print("  Medium model detected - suitable for all tasks")
            else:
                print("  Large model detected - excellent for complex tasks")
            print("  Using single-model mode: " + config.model.model)
        else:
            print("  Assign models to roles (press Enter to use default: " + config.model.model + ")")
            roles = {
                "router": "Lightweight model for fast classification",
                "planner": "Model for reasoning and planning",
                "executor": "General-purpose model for task execution",
                "summarizer": "Model for compression and summarization",
            }
            fallbacks = []
            for role, desc in roles.items():
                m = self._ask("  " + role + " (" + desc + ")", default=config.model.model)
                fallbacks.append({"provider": config.model.provider, "model": m, "base_url": config.model.base_url, "role": role})
            config.fallback_models = fallbacks

        self._steps_taken.append("models=configured")
        print()

    def _step_channels(self):
        """Step 5: Channel configuration."""
        print("[Step 5/7] Channels")

        if self._is_beginner:
            config.channels.cli_enabled = True
            config.channels.web_enabled = True
            config.channels.rest_api_enabled = True
            config.channels.websocket_enabled = True
            print("  Enabled: CLI, Web UI, REST API, WebSocket")
        else:
            config.channels.cli_enabled = self._ask("Enable CLI? (y/n)", default="y") == "y"
            config.channels.web_enabled = self._ask("Enable Web UI? (y/n)", default="y") == "y"
            config.channels.rest_api_enabled = self._ask("Enable REST API? (y/n)", default="y") == "y"
            config.channels.websocket_enabled = self._ask("Enable WebSocket? (y/n)", default="y") == "y"

            if config.channels.web_enabled:
                port = self._ask("Web UI port", default=str(config.channels.web_port))
                try:
                    config.channels.web_port = int(port)
                except ValueError:
                    pass

            # Optional channels
            print("\n  Optional channels (require API tokens):")
            if self._ask("Configure Discord? (y/n)", default="n") == "y":
                token = self._ask("Discord bot token (or blank to skip)", default="")
                if token:
                    config.channels.discord_enabled = True
                    config.channels.discord_token = token
            if self._ask("Configure Telegram? (y/n)", default="n") == "y":
                token = self._ask("Telegram bot token (or blank to skip)", default="")
                if token:
                    config.channels.telegram_enabled = True
                    config.channels.telegram_token = token

        self._steps_taken.append("channels=configured")
        print()

    def _step_security(self):
        """Step 6: Security settings."""
        print("[Step 6/7] Security")

        if self._is_beginner:
            # Keep secure defaults
            config.security.auth_enabled = True
            config.security.sandbox_code = True
            config.security.audit_logging = True
            config.security.dangerous_capabilities_disabled = True
            config.security.enable_computer_control = False
            print("  Secure defaults applied:")
            print("    [ON] Authentication")
            print("    [ON] Code sandboxing")
            print("    [ON] Audit logging")
            print("    [OFF] Computer control (opt-in)")
        else:
            config.security.auth_enabled = self._ask("Enable authentication? (y/n)", default="y") == "y"
            config.security.sandbox_code = self._ask("Enable code sandboxing? (y/n)", default="y") == "y"
            config.security.audit_logging = self._ask("Enable audit logging? (y/n)", default="y") == "y"
            config.security.dangerous_capabilities_disabled = self._ask("Disable dangerous capabilities? (y/n)", default="y") == "y"
            config.runtime.enable_computer_control = self._ask("Enable computer control? (y/n)", default="n") == "y"
            paths = self._ask("Allowed file paths (comma-separated)", default=str(Path.home()))
            config.security.allowed_paths = [p.strip() for p in paths.split(",")]

        self._steps_taken.append("security=configured")
        print()

    def _step_advanced(self):
        """Step 7: Advanced settings (advanced mode only)."""
        if self._is_beginner:
            print("[Step 7/7] Skipping advanced settings (beginner mode)")
            return

        print("[Step 7/7] Advanced Settings")
        if self._ask("Configure advanced settings? (y/n)", default="n") != "y":
            return

        config.model.timeout = int(self._ask("Model timeout (seconds)", default=str(config.model.timeout)))
        config.model.max_retries = int(self._ask("Max retries", default=str(config.model.max_retries)))
        config.model.temperature = float(self._ask("Default temperature", default=str(config.model.temperature)))
        config.model.max_tokens = int(self._ask("Default max tokens", default=str(config.model.max_tokens)))
        config.memory.short_term_max = int(self._ask("Short-term memory size", default=str(config.memory.short_term_max)))
        config.debug = self._ask("Enable debug mode? (y/n)", default="n") == "y"

        self._steps_taken.append("advanced=configured")
        print()


def run_wizard():
    """Entry point for the setup wizard."""
    wizard = SetupWizard()
    return wizard.run()


if __name__ == "__main__":
    run_wizard()
