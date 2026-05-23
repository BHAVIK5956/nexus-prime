"""
NEXUS PRIME - Example: REST API Client
Shows how to interact with NEXUS PRIME via REST API.
"""
import asyncio
import json

try:
    import httpx
    HAS_HTTPX = True
except ImportError:
    HAS_HTTPX = False


async def main():
    if not HAS_HTTPX:
        print("Install httpx: pip install httpx")
        return

    base_url = "http://localhost:8765"

    async with httpx.AsyncClient() as client:
        # Health check
        print("[1] Health check...")
        try:
            r = await client.get(base_url + "/api/health", timeout=5.0)
            print("  ", r.json())
        except Exception as e:
            print("  Error: " + str(e))
            print("  Make sure NEXUS PRIME is running: python -m nexus_prime.main --mode web")
            return

        # Chat
        print("[2] Chat...")
        r = await client.post(base_url + "/api/chat", json={"message": "Hello NEXUS PRIME"})
        print("  ", r.json())

        # Config
        print("[3] Config...")
        r = await client.get(base_url + "/api/config")
        print("  ", r.json())

        # Agents
        print("[4] Agents...")
        r = await client.get(base_url + "/api/agents")
        data = r.json()
        for name, stats in data.items():
            print("  " + name + ": " + str(stats["calls"]) + " calls")

        # Tools
        print("[5] Tools...")
        r = await client.get(base_url + "/api/tools")
        tools = r.json()
        for tool in tools:
            print("  - " + tool["name"] + ": " + tool["description"])

        # Metrics
        print("[6] Metrics...")
        r = await client.get(base_url + "/api/metrics")
        print("  ", json.dumps(r.json(), indent=2)[:300])


if __name__ == "__main__":
    asyncio.run(main())
