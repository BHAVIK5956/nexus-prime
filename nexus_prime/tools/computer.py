"""
NEXUS PRIME - Computer Control Tool (Opt-in, Disabled by Default)
Requires: pip install pyautogui
"""
import asyncio
from nexus_prime.tools.registry import registry, ToolManifest
from nexus_prime.config.settings import config
from nexus_prime.security.policies import policies
from nexus_prime.security.audit import audit

try:
    import pyautogui
    HAS_PYAUTOGUI = True
except ImportError:
    HAS_PYAUTOGUI = False


def _check_enabled():
    if not config.runtime.enable_computer_control:
        raise RuntimeError("Computer control is disabled. Set runtime.enable_computer_control = true")
    if not HAS_PYAUTOGUI:
        raise RuntimeError("pyautogui not installed. Run: pip install pyautogui")


async def computer_screenshot(path: str = None) -> str:
    _check_enabled()
    import time
    if not path:
        path = "/tmp/nexus_computer_" + str(int(time.time())) + ".png"
    pyautogui.screenshot().save(path)
    audit.log("computer_screenshot", "agent", path)
    return "Screenshot saved to " + path

async def computer_click(x: int, y: int) -> str:
    _check_enabled()
    pyautogui.click(x, y)
    audit.log("computer_click", "agent", str(x) + "," + str(y))
    return "Clicked at (" + str(x) + ", " + str(y) + ")"

async def computer_type(text: str, interval: float = 0.05) -> str:
    _check_enabled()
    text = policies.sanitize_input(text)
    pyautogui.typewrite(text, interval=interval)
    audit.log("computer_type", "agent", "text_input")
    return "Typed: " + text[:50]

async def computer_hotkey(*keys: str) -> str:
    _check_enabled()
    pyautogui.hotkey(*keys)
    audit.log("computer_hotkey", "agent", ",".join(keys))
    return "Hotkey: " + "+".join(keys)

async def computer_move(x: int, y: int) -> str:
    _check_enabled()
    pyautogui.moveTo(x, y)
    return "Moved to (" + str(x) + ", " + str(y) + ")"


def register_computer_tools():
    if not HAS_PYAUTOGUI or not config.runtime.enable_computer_control:
        return
    registry.register("computer_screenshot", computer_screenshot, ToolManifest(name="computer_screenshot", description="Take a screenshot", category="computer", safe=False, permissions=["system"]))
    registry.register("computer_click", computer_click, ToolManifest(name="computer_click", description="Click at coordinates", category="computer", safe=False, permissions=["system"]))
    registry.register("computer_type", computer_type, ToolManifest(name="computer_type", description="Type text", category="computer", safe=False, permissions=["system"]))
    registry.register("computer_hotkey", computer_hotkey, ToolManifest(name="computer_hotkey", description="Press hotkey", category="computer", safe=False, permissions=["system"]))
    registry.register("computer_move", computer_move, ToolManifest(name="computer_move", description="Move mouse", category="computer", safe=False, permissions=["system"]))
