"""
Example NEXUS PRIME Plugin
"""
PLUGIN_NAME = "hello_world"
PLUGIN_VERSION = "0.1.0"

def hello(name: str = "World") -> str:
    """Say hello."""
    return f"Hello from NEXUS PRIME plugin, {name}!"

def get_info() -> dict:
    """Get plugin info."""
    return {
        "name": PLUGIN_NAME,
        "version": PLUGIN_VERSION,
        "description": "Example plugin"
    }

if __name__ == "__main__":
    print(hello("NEXUS PRIME"))
