from nexus_prime.tools.registry import ToolRegistry, registry, ToolResult

# Import built-in tools (auto-registers)
import nexus_prime.tools.builtin

# Import browser tools (auto-registers if playwright available)
try:
    import nexus_prime.tools.browser
    nexus_prime.tools.browser.register_browser_tools()
except Exception:
    pass

# Import computer tools (only registers if enabled in config)
try:
    import nexus_prime.tools.computer
    nexus_prime.tools.computer.register_computer_tools()
except Exception:
    pass
