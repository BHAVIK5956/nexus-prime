"""
NEXUS PRIME - Browser Automation Tool
Requires: pip install playwright
"""
import asyncio
from typing import Optional, Dict, List
from nexus_prime.tools.registry import registry, ToolManifest
from nexus_prime.security.policies import policies

try:
    from playwright.async_api import async_playwright
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False


class BrowserSession:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self._history: List[Dict] = []

    async def start(self, headless: bool = True):
        if not HAS_PLAYWRIGHT:
            raise RuntimeError("playwright not installed. Run: pip install playwright && playwright install")
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=headless)
        self.context = await self.browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent="NexusPrime/0.1"
        )
        self.page = await self.context.new_page()

    async def navigate(self, url: str) -> str:
        if not self.page:
            raise RuntimeError("Browser not started.")
        ok, msg = policies.check_input(url)
        if not ok:
            return "Blocked: " + msg
        response = await self.page.goto(url, wait_until="domcontentloaded", timeout=30000)
        self._history.append({"action": "navigate", "url": url, "status": response.status if response else 0})
        title = await self.page.title()
        return "Navigated to " + url + " (title: " + title + ")"

    async def click(self, selector: str) -> str:
        if not self.page:
            raise RuntimeError("Browser not started.")
        await self.page.click(selector, timeout=10000)
        return "Clicked: " + selector

    async def type_text(self, selector: str, text: str) -> str:
        if not self.page:
            raise RuntimeError("Browser not started.")
        text = policies.sanitize_input(text)
        await self.page.fill(selector, text)
        return "Typed into: " + selector

    async def extract_text(self, selector: str = "body") -> str:
        if not self.page:
            raise RuntimeError("Browser not started.")
        elements = await self.page.query_selector_all(selector)
        texts = []
        for el in elements:
            t = await el.inner_text()
            if t.strip():
                texts.append(t.strip())
        return "\n".join(texts[:50])

    async def screenshot(self, path: str = None) -> str:
        if not self.page:
            raise RuntimeError("Browser not started.")
        if not path:
            path = "/tmp/nexus_screenshot_" + str(int(asyncio.get_event_loop().time())) + ".png"
        await self.page.screenshot(path=path)
        return "Screenshot saved to " + path

    async def get_links(self) -> list:
        if not self.page:
            raise RuntimeError("Browser not started.")
        links = await self.page.evaluate(
            "() => Array.from(document.querySelectorAll('a[href]')).map(a => ({text: a.innerText.trim().substring(0,100), href: a.href})).filter(l => l.text && l.href.startsWith('http'))"
        )
        return links[:50]

    async def close(self):
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()


_browser_session: Optional[BrowserSession] = None


async def browser_start(headless: bool = True) -> str:
    global _browser_session
    _browser_session = BrowserSession()
    await _browser_session.start(headless=headless)
    return "Browser started"

async def browser_navigate(url: str) -> str:
    if not _browser_session:
        return "Browser not started."
    return await _browser_session.navigate(url)

async def browser_click(selector: str) -> str:
    if not _browser_session:
        return "Browser not started."
    return await _browser_session.click(selector)

async def browser_type(selector: str, text: str) -> str:
    if not _browser_session:
        return "Browser not started."
    return await _browser_session.type_text(selector, text)

async def browser_extract(selector: str = "body") -> str:
    if not _browser_session:
        return "Browser not started."
    return await _browser_session.extract_text(selector)

async def browser_screenshot(path: str = None) -> str:
    if not _browser_session:
        return "Browser not started."
    return await _browser_session.screenshot(path)

async def browser_links() -> str:
    if not _browser_session:
        return "[]"
    import json
    links = await _browser_session.get_links()
    return json.dumps(links, indent=2)

async def browser_close() -> str:
    global _browser_session
    if _browser_session:
        await _browser_session.close()
        _browser_session = None
    return "Browser closed"


def register_browser_tools():
    if not HAS_PLAYWRIGHT:
        return
    registry.register("browser_start", browser_start, ToolManifest(name="browser_start", description="Start a browser session", category="browser", safe=True))
    registry.register("browser_navigate", browser_navigate, ToolManifest(name="browser_navigate", description="Navigate to a URL", category="browser", safe=True))
    registry.register("browser_click", browser_click, ToolManifest(name="browser_click", description="Click an element", category="browser", safe=True))
    registry.register("browser_type", browser_type, ToolManifest(name="browser_type", description="Type into an element", category="browser", safe=False))
    registry.register("browser_extract", browser_extract, ToolManifest(name="browser_extract", description="Extract text from page", category="browser", safe=True))
    registry.register("browser_screenshot", browser_screenshot, ToolManifest(name="browser_screenshot", description="Take a screenshot", category="browser", safe=True))
    registry.register("browser_links", browser_links, ToolManifest(name="browser_links", description="Get all links on page", category="browser", safe=True))
    registry.register("browser_close", browser_close, ToolManifest(name="browser_close", description="Close browser session", category="browser", safe=True))
