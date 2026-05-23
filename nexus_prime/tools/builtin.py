"""
NEXUS PRIME - Built-in Tools
"""
import os
import subprocess
import urllib.request
import json
import re
from pathlib import Path
from nexus_prime.tools.registry import registry, ToolManifest

def register_builtin_tools():
    registry.register("web_fetch", web_fetch, ToolManifest(name="web_fetch", description="Fetch content from a URL", parameters={"url": "string", "max_length": "int"}, category="web", safe=True))
    registry.register("file_read", file_read, ToolManifest(name="file_read", description="Read a file", parameters={"path": "string", "limit": "int"}, category="file", safe=True))
    registry.register("file_write", file_write, ToolManifest(name="file_write", description="Write content to a file", parameters={"path": "string", "content": "string"}, category="file", safe=False))
    registry.register("shell_exec", shell_exec, ToolManifest(name="shell_exec", description="Execute a shell command", parameters={"command": "string", "timeout": "int"}, category="system", safe=False))
    registry.register("list_dir", list_dir, ToolManifest(name="list_dir", description="List directory contents", parameters={"path": "string"}, category="file", safe=True))
    registry.register("summarize", summarize_text, ToolManifest(name="summarize", description="Summarize text content", parameters={"text": "string", "max_length": "int"}, category="text", safe=True))

async def web_fetch(url: str, max_length: int = 5000) -> str:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "NexusPrime/0.1"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            content = resp.read().decode("utf-8", errors="replace")
        text = re.sub(r"<[^>]+>", " ", content)
        text = re.sub(r"\s+", " ", text).strip()
        return text[:max_length]
    except Exception as e:
        return f"Error fetching {url}: {e}"

def file_read(path: str, limit: int = 500) -> str:
    try:
        p = Path(path)
        if not p.exists():
            return f"File not found: {path}"
        with open(p, "r", errors="replace") as f:
            lines = f.readlines()[:limit]
        return "".join(lines)
    except Exception as e:
        return f"Error reading {path}: {e}"

def file_write(path: str, content: str) -> str:
    try:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "w") as f:
            f.write(content)
        return f"Written {len(content)} bytes to {path}"
    except Exception as e:
        return f"Error writing {path}: {e}"

def shell_exec(command: str, timeout: int = 60) -> str:
    blocked = ["rm -rf /", "mkfs", "dd if=", ":(){:|:&};:"]
    for b in blocked:
        if b in command:
            return f"Blocked dangerous command: {b}"
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=timeout)
        output = result.stdout
        if result.stderr:
            output += f"\nSTDERR: {result.stderr}"
        return output[:5000]
    except subprocess.TimeoutExpired:
        return f"Command timed out after {timeout}s"
    except Exception as e:
        return f"Error: {e}"

def list_dir(path: str = ".") -> str:
    try:
        p = Path(path)
        if not p.exists():
            return f"Path not found: {path}"
        items = []
        for item in sorted(p.iterdir()):
            prefix = "DIR " if item.is_dir() else "FILE"
            size = item.stat().st_size if item.is_file() else 0
            items.append(f"{prefix} {item.name} ({size} bytes)")
        return "\n".join(items[:100])
    except Exception as e:
        return f"Error: {e}"

def summarize_text(text: str, max_length: int = 300) -> str:
    sentences = text.replace("! ", ". ").replace("? ", ". ").split(". ")
    summary = ". ".join(sentences[:5])
    if len(summary) > max_length:
        summary = summary[:max_length] + "..."
    return summary

register_builtin_tools()
