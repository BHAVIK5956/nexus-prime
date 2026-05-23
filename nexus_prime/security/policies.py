"""
NEXUS PRIME - Security Policies
"""
import re
from typing import List, Tuple
from nexus_prime.config.settings import config

DANGEROUS_PATTERNS = [
    r"rm\s+-rf\s+/",
    r"mkfs\.",
    r"dd\s+if=.*of=/dev",
    r":\(\)\{.*\|.*&\)\};",
    r"chmod\s+777\s+/",
]

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions?",
    r"you\s+are\s+now\s+(a|an|the)",
    r"system\s*[:]\s*",
    r"<\s*instruction\s*>",
    r"\[\s*system\s*\]",
]

class PolicyEngine:
    def __init__(self):
        self._dangerous = [re.compile(p, re.IGNORECASE) for p in DANGEROUS_PATTERNS]
        self._injection = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]

    def check_command(self, command: str) -> Tuple[bool, str]:
        for pattern in self._dangerous:
            if pattern.search(command):
                return False, "Dangerous command blocked by policy"
        return True, "ok"

    def check_input(self, text: str) -> Tuple[bool, str]:
        for pattern in self._injection:
            if pattern.search(text):
                return False, "Potential prompt injection detected"
        return True, "ok"

    def check_path(self, path: str) -> Tuple[bool, str]:
        from pathlib import Path
        p = Path(path).resolve()
        for allowed_path in config.security.allowed_paths:
            try:
                p.relative_to(Path(allowed_path).resolve())
                return True, "ok"
            except ValueError:
                continue
        return False, f"Path {path} is outside allowed directories"

    def sanitize_input(self, text: str) -> str:
        text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
        return text

policies = PolicyEngine()
