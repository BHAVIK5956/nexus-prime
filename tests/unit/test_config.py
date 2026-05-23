"""Tests for configuration system."""
import pytest
import tempfile
import os
from pathlib import Path

def test_default_config():
    from nexus_prime.config.settings import NexusConfig
    cfg = NexusConfig()
    assert cfg.version == "0.1.0"
    assert cfg.model.provider == "ollama"
    assert cfg.runtime.mode in ("reduced", "standard", "enhanced")
    assert cfg.security.dangerous_capabilities_disabled is True

def test_config_env_override():
    from nexus_prime.config.settings import NexusConfig
    os.environ["NEXUS_MODEL"] = "test-model"
    os.environ["NEXUS_PROVIDER"] = "test-provider"
    try:
        cfg = NexusConfig()
        cfg._apply_env_overrides()
        assert cfg.model.model == "test-model"
        assert cfg.model.provider == "test-provider"
    finally:
        del os.environ["NEXUS_MODEL"]
        del os.environ["NEXUS_PROVIDER"]

def test_config_merge():
    from nexus_prime.config.settings import NexusConfig
    cfg = NexusConfig()
    cfg._merge({"model": {"model": "merged-model"}, "debug": True})
    assert cfg.model.model == "merged-model"
    assert cfg.debug is True
