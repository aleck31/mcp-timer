"""MCP Timer Server - Wait and scheduled timing tools for AI agents."""

from mcp.server import MCPServer

from .tools import countdown, cron_wait, timeout_guard, timestamp, wait, wait_until

mcp = MCPServer("timer", version="0.2.2")

# Register tools
mcp.tool()(wait)
mcp.tool()(wait_until)
mcp.tool()(cron_wait)
mcp.tool()(countdown)
mcp.tool()(timeout_guard)
mcp.tool()(timestamp)


def main():
    mcp.run(transport="stdio")
