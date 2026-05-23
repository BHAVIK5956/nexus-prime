"""
NEXUS PRIME - Basic Usage Example
"""
import asyncio
from nexus_prime.agents.orchestration import OrchestrationAgent
from nexus_prime.memory.short_term import short_term
from nexus_prime.tools.registry import registry

async def main():
    # Initialize the orchestration agent
    agent = OrchestrationAgent()
    
    # Execute a task
    result = await agent.execute("Plan a simple web application", {})
    print("Result:", result.output)
    
    # Store something in memory
    short_term.store("User prefers Python for backend development", {"type": "preference"})
    
    # Search memory
    results = short_term.search("python")
    print(f"Found {len(results)} memories about Python")
    
    # List available tools
    tools = registry.list_tools()
    print(f"Available tools: {len(tools)}")
    for tool in tools:
        print(f"  - {tool['name']}: {tool['description']}")
    
    # Show agent stats
    stats = agent.get_all_stats()
    print("\nAgent Statistics:")
    for name, s in stats.items():
        print(f"  {name}: {s['calls']} calls, {s['errors']} errors")

if __name__ == "__main__":
    asyncio.run(main())
