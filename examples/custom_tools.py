"""
NEXUS PRIME - Example: Custom Tool
Shows how to create and register a custom tool.
"""
import asyncio
from nexus_prime.tools.registry import registry, ToolManifest


def register_custom_tools():
    """Register custom tools."""

    # Weather tool (mock)
    registry.register("weather", get_weather, ToolManifest(
        name="weather",
        description="Get weather for a city (mock data)",
        parameters={"city": "string", "units": "string"},
        category="utility",
        safe=True
    ))

    # Calculator tool
    registry.register("calculator", calculate, ToolManifest(
        name="calculator",
        description="Evaluate a math expression",
        parameters={"expression": "string"},
        category="utility",
        safe=True
    ))

    # Text stats tool
    registry.register("text_stats", text_statistics, ToolManifest(
        name="text_stats",
        description="Get statistics about text",
        parameters={"text": "string"},
        category="text",
        safe=True
    ))


async def get_weather(city: str, units: str = "celsius") -> str:
    """Mock weather tool."""
    import random
    temp = random.randint(15, 30)
    conditions = ["sunny", "cloudy", "rainy", "partly cloudy"]
    condition = random.choice(conditions)
    return "Weather in " + city + ": " + condition + ", " + str(temp) + " degrees " + units


async def calculate(expression: str) -> str:
    """Safe calculator - only allows basic math."""
    import re
    # Only allow numbers and basic operators
    if not re.match(r'^[0-9+\-*/().\s]+$', expression):
        return "Error: Only basic math expressions allowed"
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return "Result: " + str(result)
    except Exception as e:
        return "Error: " + str(e)


async def text_statistics(text: str) -> str:
    """Get statistics about text."""
    words = text.split()
    sentences = text.replace("! ", ". ").replace("? ", ". ").split(". ")
    chars = len(text)
    lines = text.split("\n")
    return (
        "Text Statistics:\n"
        "  Characters: " + str(chars) + "\n"
        "  Words: " + str(len(words)) + "\n"
        "  Sentences: " + str(len([s for s in sentences if s.strip()])) + "\n"
        "  Lines: " + str(len(lines)) + "\n"
        "  Avg word length: " + str(round(sum(len(w) for w in words) / max(len(words), 1), 1))
    )


async def main():
    register_custom_tools()

    # Test weather
    result = await registry.call("weather", city="London", units="celsius")
    print(result.output)
    print()

    # Test calculator
    result = await registry.call("calculator", expression="(10 + 20) * 3 - 5")
    print(result.output)
    print()

    # Test text stats
    result = await registry.call("text_stats", text="Hello world. This is a test. NEXUS PRIME is great!")
    print(result.output)
    print()

    # List all tools
    print("All registered tools:")
    for tool in registry.list_tools():
        print("  - " + tool["name"] + ": " + tool["description"])


if __name__ == "__main__":
    asyncio.run(main())
